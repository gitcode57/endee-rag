from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from services.endee import EndeeClient
from services.ingest import EmbeddingService, Ingestor
from services.llm import LLMService
import os

app = FastAPI()

# Enable CORS for frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Services initialization (using default Endee settings)
endee_client = EndeeClient(base_url="http://endee-server:8080")
embedding_service = EmbeddingService()
ingestor = Ingestor(embedding_service)
llm_service = LLMService()

INDEX_NAME = "rag_docs"

@app.on_event("startup")
async def startup_event():
    # Ensure index exists
    indexes = endee_client.list_indexes()
    if not any(idx["index_name"] == INDEX_NAME for idx in indexes):
        endee_client.create_index(INDEX_NAME, dim=embedding_service.dim)

@app.post("/ingest")
async def ingest_file(file: UploadFile = File(...)):
    if not file.filename.endswith(".md") and not file.filename.endswith(".txt"):
         raise HTTPException(status_code=400, detail="Only .md and .txt files supported")
    
    content = await file.read()
    vectors = ingestor.process_file(content, file.filename)
    success = endee_client.insert_vectors(INDEX_NAME, vectors)
    
    if not success:
        raise HTTPException(status_code=500, detail="Failed to insert vectors into Endee")
    
    return {"message": f"Successfully ingested {len(vectors)} chunks from {file.filename}"}

@app.post("/query")
async def query_rag(question: str = Form(...)):
    # 1. Embed question
    q_vector = embedding_service.embed_text(question)
    
    # 2. Search Endee
    results = endee_client.search(INDEX_NAME, q_vector, k=3)
    
    if not results or not results.get("results"):
        return {"answer": "I couldn't find any relevant information in the documents.", "context": []}
    
    # Extract context from metadata (stored by ingestor)
    # The structure from msgpack/json search return needs to be correctly mapped
    # Endee ResultSet format mapping:
    context_data = []
    full_context = ""
    
    for r in results["results"]:
        chunk_text = r.get("meta", "") # Endee returns fields as mapped in insert
        context_data.append({"text": chunk_text, "id": r.get("id")})
        full_context += chunk_text + "\n\n"

    # 3. Get answer from LLM
    answer = llm_service.answer_question(question, full_context)
    
    return {
        "answer": answer,
        "results": context_data
    }

@app.get("/health")
async def health():
    return {"status": "ok"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

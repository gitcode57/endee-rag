import os
from sentence_transformers import SentenceTransformer
import logging

logger = logging.getLogger(__name__)

class EmbeddingService:
    def __init__(self, model_name="all-MiniLM-L6-v2"):
        # Note: In a real environment, this would download the model
        # For this demo, we assume the model is available or cached
        self.model = SentenceTransformer(model_name)
        self.dim = self.model.get_sentence_embedding_dimension()

    def embed_text(self, text):
        return self.model.encode(text).tolist()

    def embed_batch(self, texts):
        return self.model.encode(texts).tolist()

class Ingestor:
    def __init__(self, embedding_service, chunk_size=500, chunk_overlap=50):
        self.embedding_service = embedding_service
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def chunk_text(self, text):
        chunks = []
        for i in range(0, len(text), self.chunk_size - self.chunk_overlap):
            chunks.append(text[i:i + self.chunk_size])
        return chunks

    def process_file(self, content, filename):
        text = content.decode("utf-8")
        chunks = self.chunk_text(text)
        
        vectors = []
        for i, chunk in enumerate(chunks):
            embedding = self.embedding_service.embed_text(chunk)
            vectors.append({
                "id": f"{filename}_{i}",
                "vector": embedding,
                "meta": chunk  # Storing original text in metadata for retrieval
            })
        return vectors

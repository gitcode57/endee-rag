# Endee RAG Assistant: AI-Powered Research & Documentation Search

**Endee RAG Assistant** is a proof-of-concept AI application demonstrating the power of the **Endee Vector Database** for Retrieval-Augmented Generation (RAG). It allows users to turn any set of technical documents into a searchable, queryable knowledge base.

## 🚀 Key Features
- **Semantic Search**: Uses deep learning embeddings to find relevant document chunks based on meaning, not just keywords.
- **RAG Q&A**: Integrates with LLMs (OpenAI) to provide natural language answers grounded in your specific documentation.
- **Real-time Ingestion**: Upload Markdown or Text files and have them indexed into Endee instantly.
- **High Performance**: Leverages Endee's optimized C++ search engine for sub-millisecond retrieval.
- **Premium UI**: Clean, modern dashboard for managing knowledge and chatting with your docs.

---

## 🏗️ System Design

The system follows a classic RAG architecture optimized for the Endee ecosystem:

1.  **Data Ingestion Pipeline**:
    - User uploads a document via the **FastAPI** backend.
    - Documents are chunked into overlapping segments to preserve context.
    - Each chunk is converted into a high-dimensional vector using the `all-MiniLM-L6-v2` model.
    - Vectors and their corresponding text (metadata) are stored in an **Endee** index (`rag_docs`).

2.  **Retrieval & Generation Flow**:
    - The user asks a question via the **Vue.js** frontend.
    - The question is embedded using the same model.
    - A K-Nearest Neighbor (KNN) search is performed in **Endee** to find the most relevant chunks.
    - The retrieved text is injected into a prompt as context for the **LLM**.
    - The LLM generates a grounded response, which is displayed along with the referenced sources.

---

## 🛠️ Performance with Endee

This project utilizes Endee as its primary vector storage and retrieval engine. Endee is chosen for:
- **SIMD Optimizations**: Rapid distance calculations using AVX2/NEON.
- **MDBX Persistence**: Industrial-grade reliability for storing document metadata.
- **Hybrid Search Capabilities**: Built-in support for both dense vectors and sparse inverted indexes.

---

## 📥 Setup Instructions

### Prerequisites
- **Docker & Docker Compose**
- **OpenAI API Key** (Optional, for Q&A functionality. If absent, the app runs in "Mock Mode")

### 1. Clone & Navigate
```bash
git clone https://github.com/[your-username]/endee.git
cd endee/apps/endee-rag
```

### 2. Configure Environment
Create a `.env` file in the `apps/endee-rag` directory:
```env
OPENAI_API_KEY=your_sk_...
```

### 3. Launch the Stack
```bash
docker compose up -d
```

This starts three services:
- **Endee Server**: Port `8080` (The Vector Database)
- **RAG Backend**: Port `8000` (FastAPI)
- **RAG Frontend**: Port `3000` (Nginx + Vue)

### 4. Use the App
1.  Open **[http://localhost:3000](http://localhost:3000)** in your browser.
2.  Upload a technical document from the `endee/docs` folder to prime the database.
3.  Ask questions like *"How do I create an index in Endee?"* or *"What are the advantages of MDBX?"*.

---

## 📂 Project Structure
```text
apps/endee-rag/
├── backend/
│   ├── main.py            # FastAPI Application & Routes
│   ├── Dockerfile         # Python Production Image
│   ├── requirements.txt   # Backend Dependencies
│   └── services/
│       ├── endee.py       # Endee HTTP Client Wrapper
│       ├── ingest.py      # Embedding & Chunking Logic
│       └── llm.py         # OpenAI Integration
├── frontend/
│   └── index.html         # Interactive UI (Tailwind + Vue)
├── docker-compose.yml     # Service Orchestration
└── README.md              # This Guide
```

---

## 📝 License
This project is part of the Endee ecosystem and is licensed under the same Apache License 2.0.

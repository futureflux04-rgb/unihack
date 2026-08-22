# Member 4: Human-in-the-Loop Review Board & RAG AI Chatbot

> **Role:** Member 4 — Review Workflow & Chatbot Lead  
> **Features Owned:** Feature 4 (Human-in-the-Loop Review Screen) & Feature 6 (RAG-based AI Chatbot)  
> **Stack:** FastAPI, Groq LLM (`llama-3.3-70b-versatile`), Vector RAG Engine, React/JSX Components

---

## 📁 Project Structure

```
member-4-review-chatbot/
│
├── review_chat_service/
│   │
│   ├── main.py                     # FastAPI application entry point & startup indexer
│   ├── config.py                   # Service configurations, thresholds & API keys
│   │
│   ├── review/
│   │   ├── __init__.py
│   │   ├── review_queue.py         # Priority queue manager & catalog state
│   │   ├── risk_detector.py        # Multi-source conflict & safety risk triage
│   │   ├── approval.py             # Single & batch approval engine
│   │   ├── rejection.py            # Field rejection & re-extraction routing
│   │   └── correction.py           # Human corrections & Active Learning telemetry
│   │
│   ├── chatbot/
│   │   ├── __init__.py
│   │   ├── chatbot.py              # Orchestrator for RAG retrieval & Groq LLM
│   │   ├── catalog_qa.py           # Catalog Q&A system prompt synthesis
│   │   └── reviewer_assistant.py   # Context-aware reviewer co-pilot prompts
│   │
│   ├── rag/
│   │   ├── __init__.py
│   │   ├── document_loader.py      # Catalog document & multi-source extractor
│   │   ├── chunker.py              # Atomic field-level semantic chunker
│   │   ├── embeddings.py           # Fast vector embedding & cosine distance
│   │   ├── vector_store.py         # In-memory vector store with metadata filters
│   │   └── retriever.py            # Hybrid BM25 keyword + dense vector search
│   │
│   ├── citations/
│   │   ├── __init__.py
│   │   ├── source_citation.py      # Citation & BoundingBox data contracts
│   │   └── citation_formatter.py   # [[fieldId:...]] tag parser & formatter
│   │
│   └── api/
│       ├── __init__.py
│       ├── review_routes.py        # FastAPI routes for review actions
│       └── chatbot_routes.py       # FastAPI routes for chat & token streaming
│
├── frontend-components/
│   ├── ReviewQueue.jsx             # Filterable queue panel with progress rings
│   ├── ReviewCard.jsx              # Field card with confidence badge & actions
│   ├── FieldEditor.jsx             # Modal for manual human corrections
│   ├── ChatWindow.jsx              # Dual-mode AI chatbot container
│   ├── ChatMessage.jsx             # Chat message bubble with citation chips
│   └── SourceCitation.jsx          # Interactive clickable citation pill
│
├── requirements.txt
└── README.md
```

---

## 🚀 Quickstart & Setup

### 1. Install Dependencies
```bash
cd member-4-review-chatbot
pip install -r requirements.txt
```

### 2. Configure Environment (Optional)
Set your Groq API Key if using custom credentials:
```bash
export GROQ_API_KEY="gsk_..."
```

### 3. Run the FastAPI Backend
```bash
uvicorn review_chat_service.main:app --host 0.0.0.0 --port 8000 --reload
```
- **Interactive Swagger Docs:** `http://localhost:8000/docs`
- **Health Check:** `http://localhost:8000/health`

---

## 📡 API Endpoints Specification

### Review Endpoints (`/api/review`)

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/review/queue` | Returns priority-ranked products with risk scoring (`?filter_type=all|critical|conflicts|done`) |
| `GET` | `/api/review/product/{id}` | Returns full product details, field risks, and decision states |
| `POST` | `/api/review/approve` | Approves a field value (`{"field_id": "f-001-01"}`) |
| `POST` | `/api/review/batch-approve` | Batch approves all fields with confidence $\ge 0.75$ (`{"product_id": "prod-001"}`) |
| `POST` | `/api/review/reject` | Rejects a field and routes for re-extraction (`{"field_id": "...", "reason": "..."}`) |
| `POST` | `/api/review/correct` | Applies human correction and posts telemetry to Member 1 Active Learning |
| `GET` | `/api/review/history/corrections`| Retrieves recent human correction audit logs |

### Chatbot Endpoints (`/api/chat`)

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/chat/completions` | Standard RAG chat completion with clickable source citations |
| `POST` | `/api/chat/stream` | Server-Sent Events (SSE) token streaming via Groq Llama 3.3 70B |
| `GET` | `/api/chat/suggestions` | Returns mode-specific suggestion prompts (`?mode=qa|reviewer`) |

---

## 🔗 Cross-Member Integration

1. **Member 1 (Active Learning & Extraction):**
   - Every human correction in `review/correction.py` sends a structured JSON payload to `ACTIVE_LEARNING_PIPELINE_URL` (`POST /api/active-learning/corrections`).
2. **Member 2 (Traceability & Catalog Publishing):**
   - When all fields are reviewed, `review/approval.py` notifies `CATALOG_PUBLISH_URL`.
   - Citations use Member 2's bounding box and document coordinate metadata for visual grounding.

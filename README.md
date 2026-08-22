# Product Catalog Intelligence Platform — Monorepo

This repository is a monorepo containing **3 independent, microservice-based FastAPI applications** designed to run independently or together as a unified product intelligence platform. Each service can be deployed separately to cloud platforms such as **Render**, **Railway**, **Fly.io**, or **AWS/GCP**.

---

## Architecture Overview

```
unihack-final/
├── product-intel-backend-CLEAN/    # Service 1: Extraction, Validation & Active Learning
├── member-2-data-knowledge/        # Service 2: Knowledge Graph, Traceability & Benchmarks
├── member-4-review-chatbot/        # Service 3: Human Review Board & RAG Chatbot
└── README.md                       # Monorepo Documentation (This File)
```

---

## Services Summary & Deployment Reference

| Service | Directory | Entry Point Module | Default Port | Production Start Command |
| :--- | :--- | :--- | :--- | :--- |
| **Service 1: Product Extraction & Validation** | `product-intel-backend-CLEAN` | `main:app` | `8000` | `uvicorn main:app --host 0.0.0.0 --port $PORT` |
| **Service 2: Knowledge & Benchmarking** | `member-2-data-knowledge` | `knowledge_service.main:app` | `8001` | `uvicorn knowledge_service.main:app --host 0.0.0.0 --port $PORT` |
| **Service 3: Review Board & RAG Chatbot** | `member-4-review-chatbot` | `review_chat_service.main:app` | `8000` | `uvicorn review_chat_service.main:app --host 0.0.0.0 --port $PORT` |

---

## 1. Service 1: Product Extraction & Validation Backend

### Directory
`product-intel-backend-CLEAN` (or `backend-member1`)

### Description
Core extraction and ingestion backend for multimodal product data. Ingests PDFs, images, CSVs, Excel sheets, and web URLs, running Vision-Language Model (Gemini VLM) extraction, cross-source validation, confidence scoring, and active learning feedback loops.

### Start Commands
- **Local Development:**
  ```bash
  cd product-intel-backend-CLEAN
  pip install -r requirements.txt
  uvicorn main:app --host 0.0.0.0 --port 8000 --reload
  ```
- **Cloud / Render Start Command:**
  ```bash
  uvicorn main:app --host 0.0.0.0 --port $PORT
  ```

### Environment Variables

| Variable | Required | Default | Description |
| :--- | :--- | :--- | :--- |
| `GEMINI_API_KEY` | **Yes** (for VLM) | `""` | Google Gemini API key for multimodal product feature extraction. |
| `GOOGLE_API_KEY` | Optional | `""` | Alternative Google GenAI API key fallback. |
| `ANTHROPIC_API_KEY` | Optional | `""` | Optional alternative LLM key fallback. |
| `PORT` | Optional | `8000` | Server binding port (automatically assigned by Render/Cloud). |

---

## 2. Service 2: Knowledge Graph & Benchmark Service

### Directory
`member-2-data-knowledge` (or `knowledge-member2`)

### Description
Traceability and ground truth knowledge service. Manages data lineage, knowledge graph construction and querying, ground truth annotations, and automated accuracy/benchmarking metrics across extracted catalog datasets.

### Start Commands
- **Local Development:**
  ```bash
  cd member-2-data-knowledge
  pip install -r requirements.txt
  uvicorn knowledge_service.main:app --host 0.0.0.0 --port 8001 --reload
  ```
- **Cloud / Render Start Command:**
  ```bash
  uvicorn knowledge_service.main:app --host 0.0.0.0 --port $PORT
  ```

### Environment Variables

| Variable | Required | Default | Description |
| :--- | :--- | :--- | :--- |
| `DATABASE_URL` | Optional | `sqlite:///./knowledge_service.db` | SQLAlchemy connection string (SQLite, PostgreSQL, MySQL). |
| `PORT` | Optional | `8001` | Server binding port (automatically assigned by Render/Cloud). |
| `HOST` | Optional | `0.0.0.0` | Host binding interface. |
| `CORS_ORIGINS` | Optional | `*` | Comma-separated list of allowed origins or `*` for all origins. |

---

## 3. Service 3: Review Board & RAG Chatbot Service

### Directory
`member-4-review-chatbot` (or `chatbot-member4`)

### Description
Human-in-the-loop confidence validation review interface, automated conflict resolution, active learning correction dispatcher, and full Retrieval-Augmented Generation (RAG) AI Chatbot with clickable source citations powered by Groq LLMs.

### Start Commands
- **Local Development:**
  ```bash
  cd member-4-review-chatbot
  pip install -r requirements.txt
  uvicorn review_chat_service.main:app --host 0.0.0.0 --port 8000 --reload
  ```
- **Cloud / Render Start Command:**
  ```bash
  uvicorn review_chat_service.main:app --host 0.0.0.0 --port $PORT
  ```

### Environment Variables

| Variable | Required | Default | Description |
| :--- | :--- | :--- | :--- |
| `GROQ_API_KEY` | **Yes** (for Chatbot) | `""` | Groq Cloud API key for fast LLM inference & RAG streaming. |
| `GROQ_MODEL` | Optional | `openai/gpt-oss-20b` | Target LLM model hosted on Groq. |
| `GROQ_API_URL` | Optional | `https://api.groq.com/openai/v1/chat/completions` | Groq chat completions endpoint URL. |
| `ACTIVE_LEARNING_PIPELINE_URL` | Optional | `http://localhost:8001/feedback` | Endpoint URL to dispatch human corrections (points to Service 1's `/feedback` route). |
| `CATALOG_PUBLISH_URL` | Optional | `http://localhost:8002` | Endpoint URL for downstream catalog publishing. |
| `PORT` | Optional | `8000` | Server binding port (automatically assigned by Render/Cloud). |
| `HOST` | Optional | `0.0.0.0` | Host binding interface. |
| `DEBUG` | Optional | `True` | FastApi debug reload mode flag. |

---

## Deploying on Render (Step-by-Step)

Because this is a monorepo, you can create **3 separate Web Services** on [Render](https://render.com) pointing to this single GitHub repository.

For each service in Render Dashboard:
1. Click **New +** → **Web Service**.
2. Select this repository.
3. Configure the settings for that specific service:

### Web Service 1 (Product Extraction Backend):
- **Name:** `product-intel-backend`
- **Root Directory:** `product-intel-backend-CLEAN`
- **Environment:** `Python 3`
- **Build Command:** `pip install -r requirements.txt`
- **Start Command:** `uvicorn main:app --host 0.0.0.0 --port $PORT`
- **Environment Variables:** Add `GEMINI_API_KEY`

### Web Service 2 (Knowledge & Benchmark):
- **Name:** `knowledge-benchmark-service`
- **Root Directory:** `member-2-data-knowledge`
- **Environment:** `Python 3`
- **Build Command:** `pip install -r requirements.txt`
- **Start Command:** `uvicorn knowledge_service.main:app --host 0.0.0.0 --port $PORT`
- **Environment Variables:** Add `DATABASE_URL` (if using Render PostgreSQL)

### Web Service 3 (Review & Chatbot):
- **Name:** `review-chatbot-service`
- **Root Directory:** `member-4-review-chatbot`
- **Environment:** `Python 3`
- **Build Command:** `pip install -r requirements.txt`
- **Start Command:** `uvicorn review_chat_service.main:app --host 0.0.0.0 --port $PORT`
- **Environment Variables:**
  - `GROQ_API_KEY`: Your Groq API key
  - `ACTIVE_LEARNING_PIPELINE_URL`: `https://product-intel-backend.onrender.com/feedback` (URL of Web Service 1)

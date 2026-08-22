# Member 2: Data Validation, Traceability, Knowledge Graph & Benchmark

This project is the core backend component for the AI-powered product catalog intelligence platform, responsible for data traceability (linking extracted specs back to original documents), structuring a local NetworkX-based Knowledge Graph for compatibility checks, tracking manually annotated Ground Truth data, and evaluating performance benchmarks (accuracy, precision, recall, auto-approval rates, and time saved metrics).

## 1. Responsibilities

- **Traceability**: Track bounding boxes, text snippets, and document location formats (page numbers, rows, sheets/cells, URL paragraphs) to map extracted values back to their ingested source files.
- **Knowledge Graph**: Maintain relationships between products, brands, categories, and specifications in an inline DiGraph using NetworkX (serializable to JSON).
- **Ground Truth**: Manage JSON-based annotations of manually verified product attributes.
- **Benchmark Dashboard Backend**: Aggregate database state against ground truth to calculate and export timestamped JSON reports representing extraction quality (precision, recall, accuracy) and operational efficiency (time saved, auto-approval rates).
- **FastAPI Routing**: Expose APIs for other teammates (Member 1 Ingestion, Member 3 Frontend, Member 4 chatbot/human review) to easily connect and interact.

---

## 2. Directory Structure

```text
member-2-data-knowledge/
│
├── knowledge_service/
│   │
│   ├── __init__.py
│   ├── main.py              # Application entrypoint & CORS config
│   ├── config.py            # Environment configurations & paths
│   ├── database.py          # SQLAlchemy SQLite connection & tables
│   │
│   ├── traceability/
│   │   ├── __init__.py
│   │   ├── source_mapper.py      # Field to ingested source mapping
│   │   ├── location_mapper.py    # Region/coordinate layout converters
│   │   ├── snippet_extractor.py  # Safe contextual text extraction
│   │   └── bounding_box.py       # Bbox creator, validator & normalizer
│   │
│   ├── knowledge_graph/
│   │   ├── __init__.py
│   │   ├── graph.py              # DiGraph manager with save/load methods
│   │   ├── product_nodes.py      # Product node formatting
│   │   ├── category_nodes.py     # Dynamic Category node formatting
│   │   ├── relationships.py      # Edge validations (BELONGS_TO, etc.)
│   │   └── compatibility.py      # Rule-based specifications matching engine
│   │
│   ├── ground_truth/
│   │   ├── __init__.py
│   │   ├── ground_truth.json     # Ground truth storage file
│   │   ├── annotation.py         # GT loader/saver/editor
│   │   └── comparison.py         # AI extraction vs Ground Truth comparison
│   │
│   ├── benchmark/
│   │   ├── __init__.py
│   │   ├── accuracy.py           # TP / expected fields
│   │   ├── precision.py          # TP / total predictions
│   │   ├── recall.py             # TP / total expected
│   │   ├── auto_approval.py      # auto-approved / total fields
│   │   ├── time_saved.py         # ((manual_time - ai_time)/manual_time)*100
│   │   └── report.py             # Report generator & exporter
│   │
│   └── api/
│       ├── __init__.py
│       ├── traceability_routes.py# GET/POST coordinates & source info
│       ├── graph_routes.py       # Node additions & compatibility queries
│       └── benchmark_routes.py   # Run metrics, get latest, list history
│
├── data/
│   ├── products/
│   ├── ground_truth/             # Benchmark ground truth targets
│   └── benchmark_results/        # Historical metrics runs
│
├── tests/
│   ├── __init__.py
│   └── test_service.py           # pytest suite
│
├── requirements.txt
├── .env.example
├── .env
└── README.md
```

---

## 3. Database Schema

The database utilizes SQLite (`sqlite:///./knowledge_service.db`) via SQLAlchemy:

- **Source**: Stores document type details (PDF, Image, CSV, Excel, URL) and page details.
- **Product**: Key details of ingested items (`product_name`, `brand`, `category`, `sku`).
- **ExtractedField**: Field-level predictions containing values, AI confidence scoring, and review parameters (`auto_approved`, `review_required`, `review_time`, `manual_time`).
- **TraceabilityRecord**: Maps a field back to its source file with coordinate arrays (`bbox_x1`, `bbox_y1`, `bbox_x2`, `bbox_y2`), source-specific strings (`source_location`), and the exact contextual sentence (`snippet`).

---

## 4. Getting Started

### Installation
1. Install Python 3.11+
2. Navigate into the project folder:
   ```bash
   cd member-2-data-knowledge
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### Setup Configuration
1. Initialize environment variables from `.env.example`:
   ```bash
   copy .env.example .env
   ```

### Seed Sample Data
Run the seeding script to set up a sample catalog (5 products across Laptop, Mobile, Charger, Printer, and Ink Cartridge), graph rules, and ground truth annotations:
```bash
python -m knowledge_service.seed_sample_data
```

### Running the Server
Start the Uvicorn development server:
```bash
uvicorn knowledge_service.main:app --reload
```
- Interactive Swagger docs will be available at: **`http://localhost:8000/docs`**
- App health check: **`http://localhost:8000/health`**

---

## 5. API Endpoints

### Traceability Routes
- `POST /api/traceability`: Link a field extraction to its source file, page/index, and bounding box.
- `GET /api/traceability/{product_id}`: Retrieve all source mapping records for a product.
- `GET /api/traceability/{product_id}/{field_name}`: Retrieve source location for a specific attribute.

### Knowledge Graph Routes
- `POST /api/graph/product`: Add a product, brand, category, specifications, and relationships to the NetworkX graph.
- `GET /api/graph/product/{product_id}`: Fetch product attributes and its specifications from the graph.
- `GET /api/graph/product/{product_id}/related`: Search same brand/category or RELATED_TO neighbors.
- `GET /api/graph/product/{product_id}/compatible`: Evaluates spec-based compatibility rules:
  - **Laptop + Charger** (USB-C & Voltage match)
  - **Mobile + Charger** (Connector type match)
  - **Printer + Ink Cartridge** (Model compatibility match)
  - **Camera + Lens** (Lens mount match)
- `GET /api/graph`: Returns the entire graph serialized in standard JSON format.

### Benchmark Routes
- `POST /api/benchmark/calculate`: Calculate metrics against ground truth, save timestamped JSON, and return.
- `GET /api/benchmark/latest`: Fetch the latest calculated metrics.
- `GET /api/benchmark/history`: Get a summary of all benchmark runs.

---

## 6. Testing

Run tests using pytest:
```bash
python -m pytest tests/
```

---

## 7. Teammate Integration Guide

### Member 1: Multi-source Ingestion & Extraction
- After extracting product attributes, send the extraction results and coordinate mappings to `POST /api/traceability`.
- Ensure you send `review_time` (how long the model processed or human took) and `manual_time` (estimated time to write it manually) to enable correct benchmarking.

### Member 3: Frontend & Live Diff
- Use `GET /api/traceability/{product_id}` to retrieve bounding boxes (`bbox`) and `snippet` to highlight text inside the source PDF viewer or image when the user clicks on an attribute.
- Use `GET /api/benchmark/latest` to populate the dashboard metrics.

### Member 4: Chatbot & Review Workflow
- Query `GET /api/graph/product/{product_id}/compatible` to answer questions about whether accessories work with a product.
- Retrieve source citation information using `GET /api/traceability/{product_id}` to supply grounding links to the RAG LLM.

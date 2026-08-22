import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env file
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./knowledge_service.db")
PORT = int(os.getenv("PORT", "8001"))
HOST = os.getenv("HOST", "0.0.0.0")

# CORS Origins
cors_raw = os.getenv("CORS_ORIGINS", "*")
CORS_ORIGINS = [origin.strip() for origin in cors_raw.split(",") if origin.strip()]

# Data directories
DATA_DIR = BASE_DIR / "data"
PRODUCTS_DATA_DIR = DATA_DIR / "products"
GROUND_TRUTH_DATA_DIR = DATA_DIR / "ground_truth"
BENCHMARK_RESULTS_DIR = DATA_DIR / "benchmark_results"

# Ensure data directories exist
PRODUCTS_DATA_DIR.mkdir(parents=True, exist_ok=True)
GROUND_TRUTH_DATA_DIR.mkdir(parents=True, exist_ok=True)
BENCHMARK_RESULTS_DIR.mkdir(parents=True, exist_ok=True)

# Default paths for local state files
KNOWLEDGE_GRAPH_FILE = DATA_DIR / "knowledge_graph.json"
GROUND_TRUTH_FILE = GROUND_TRUTH_DATA_DIR / "ground_truth.json"

import os
import json
from typing import Dict, Any, List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from knowledge_service.database import get_db
from knowledge_service.config import BENCHMARK_RESULTS_DIR
from knowledge_service.benchmark.report import generate_benchmark_report

router = APIRouter(prefix="/api/benchmark", tags=["benchmark"])

@router.post("/calculate")
def calculate_benchmark(db: Session = Depends(get_db)):
    """
    Triggers calculation of accuracy, precision, recall, auto-approval rate, and time saved.
    Compares database state against ground_truth.json and saves a timestamped report.
    """
    try:
        report = generate_benchmark_report(db)
        return {
            "success": True,
            "data": report,
            "message": "Benchmark calculations completed and saved successfully"
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "success": False,
                "data": None,
                "message": f"Failed to calculate benchmark: {str(e)}"
            }
        )

@router.get("/latest")
def get_latest_benchmark(db: Session = Depends(get_db)):
    """
    Retrieves the latest calculated benchmark report from the local directory.
    If no reports exist, automatically triggers a new calculation.
    """
    try:
        if not BENCHMARK_RESULTS_DIR.exists():
            BENCHMARK_RESULTS_DIR.mkdir(parents=True, exist_ok=True)

        files = [f for f in os.listdir(BENCHMARK_RESULTS_DIR) if f.startswith("benchmark_") and f.endswith(".json")]
        if not files:
            # Trigger run automatically
            report = generate_benchmark_report(db)
            return {
                "success": True,
                "data": report,
                "message": "No historical benchmarks found; new report calculated"
            }

        # Sort to get the latest by name (since filenames contain ISO/timestamp)
        files.sort(reverse=True)
        latest_file = BENCHMARK_RESULTS_DIR / files[0]
        
        with open(latest_file, 'r', encoding='utf-8') as f:
            report = json.load(f)

        return {
            "success": True,
            "data": report,
            "message": "Latest benchmark report retrieved successfully"
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "success": False,
                "data": None,
                "message": f"Failed to retrieve latest benchmark: {str(e)}"
            }
        )

@router.get("/history")
def get_benchmark_history():
    """
    Lists metadata and summaries of all historical benchmark runs.
    """
    try:
        if not BENCHMARK_RESULTS_DIR.exists():
            return {
                "success": True,
                "data": [],
                "message": "No benchmark history found"
            }

        files = [f for f in os.listdir(BENCHMARK_RESULTS_DIR) if f.startswith("benchmark_") and f.endswith(".json")]
        files.sort(reverse=True)

        history = []
        for file in files:
            filepath = BENCHMARK_RESULTS_DIR / file
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                history.append({
                    "filename": file,
                    "timestamp": data.get("timestamp"),
                    "accuracy": data.get("accuracy"),
                    "precision": data.get("precision"),
                    "recall": data.get("recall"),
                    "auto_approval_rate": data.get("auto_approval_rate"),
                    "time_saved_percentage": data.get("time_saved_percentage"),
                    "total_products": data.get("total_products"),
                    "total_fields": data.get("total_fields")
                })
            except Exception:
                # Skip corrupted files
                continue

        return {
            "success": True,
            "data": history,
            "message": "Benchmark history retrieved successfully"
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "success": False,
                "data": None,
                "message": f"Failed to retrieve benchmark history: {str(e)}"
            }
        )

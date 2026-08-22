import json
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional
from sqlalchemy.orm import Session

from knowledge_service.config import BENCHMARK_RESULTS_DIR
from knowledge_service.database import ExtractedField, Product
from knowledge_service.ground_truth.annotation import load_ground_truth
from knowledge_service.ground_truth.comparison import compare_field_values

from knowledge_service.benchmark.accuracy import calculate_accuracy
from knowledge_service.benchmark.precision import calculate_precision
from knowledge_service.benchmark.recall import calculate_recall
from knowledge_service.benchmark.auto_approval import calculate_auto_approval_rate
from knowledge_service.benchmark.time_saved import calculate_time_saved

def generate_benchmark_report(db: Session, gt_filepath: Optional[Path | str] = None) -> Dict[str, Any]:
    """
    Generates a unified benchmark report comparing database-extracted fields against ground truth.
    Saves the report with a timestamped filename under data/benchmark_results/.
    Handles empty data and zero-division cases gracefully.
    """
    # 1. Load ground truth
    gt_data = load_ground_truth(gt_filepath)
    
    # 2. Get all products from DB for lookup
    db_products = db.query(Product).all()
    product_ids = [p.id for p in db_products]
    
    # Pre-fetch all extracted fields from database
    db_fields = db.query(ExtractedField).all()
    
    # Group db fields by product_id
    extracted_by_prod: Dict[str, Dict[str, ExtractedField]] = {}
    for f in db_fields:
        if f.product_id not in extracted_by_prod:
            extracted_by_prod[f.product_id] = {}
        extracted_by_prod[f.product_id][f.field_name] = f

    # Metrics counters
    total_gt_fields = 0
    true_positives = 0
    false_positives = 0
    false_negatives = 0
    
    total_auto_approved = 0
    total_db_fields = len(db_fields)
    
    total_manual_time = 0.0
    total_ai_time = 0.0

    # Evaluate ground truth vs extraction
    for prod_id, gt_entry in gt_data.items():
        gt_fields = gt_entry.get("fields", {})
        ext_fields = extracted_by_prod.get(prod_id, {})
        
        for field_name, expected_value in gt_fields.items():
            total_gt_fields += 1
            ext_field = ext_fields.get(field_name)
            
            if ext_field is not None:
                correct = compare_field_values(expected_value, ext_field.field_value)
                if correct:
                    true_positives += 1
                else:
                    false_positives += 1
                    false_negatives += 1
            else:
                # Field expected in GT but missing in DB
                false_negatives += 1

    # Also count database fields that are NOT in GT as false positives
    for prod_id, ext_fields in extracted_by_prod.items():
        gt_fields = gt_data.get(prod_id, {}).get("fields", {})
        for field_name, ext_field in ext_fields.items():
            if field_name not in gt_fields:
                false_positives += 1

    # Gather times & auto-approval from DB fields
    for ext_field in db_fields:
        if ext_field.auto_approved:
            total_auto_approved += 1
        total_manual_time += ext_field.manual_time
        total_ai_time += ext_field.review_time

    # Calculate metrics
    accuracy = calculate_accuracy(true_positives, total_gt_fields)
    precision = calculate_precision(true_positives, false_positives)
    recall = calculate_recall(true_positives, false_negatives)
    auto_approval_rate = calculate_auto_approval_rate(total_auto_approved, total_db_fields)
    time_saved = calculate_time_saved(total_manual_time, total_ai_time)

    # Compile report
    report = {
        "timestamp": datetime.utcnow().isoformat(),
        "accuracy": accuracy,
        "precision": precision,
        "recall": recall,
        "auto_approval_rate": auto_approval_rate,
        "time_saved_percentage": time_saved,
        "total_products": len(product_ids),
        "total_fields": total_db_fields,
        "total_gt_products": len(gt_data),
        "total_gt_fields": total_gt_fields
    }

    # Save to timestamped file in data/benchmark_results/
    timestamp_str = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    filename = f"benchmark_{timestamp_str}.json"
    save_path = BENCHMARK_RESULTS_DIR / filename
    
    try:
        BENCHMARK_RESULTS_DIR.mkdir(parents=True, exist_ok=True)
        with open(save_path, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2)
    except Exception as e:
        print(f"Error saving benchmark report file: {e}")

    return report

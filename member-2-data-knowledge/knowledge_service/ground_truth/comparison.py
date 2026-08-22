from typing import Dict, Any, List, Optional

def normalize_value(val: Any) -> str:
    """
    Utility to normalize values for comparison (strips whitespace, lowercase).
    """
    if val is None:
        return ""
    return str(val).strip().lower()

def compare_field_values(expected: str, predicted: str) -> bool:
    """
    Compares two string values. Returns True if they match, ignoring case and whitespace.
    """
    return normalize_value(expected) == normalize_value(predicted)

def compare_product_fields(
    ground_truth_fields: Dict[str, str], 
    extracted_fields: Dict[str, str]
) -> List[Dict[str, Any]]:
    """
    Compares AI-extracted fields against ground truth fields for a single product.
    Returns a list of field-level comparison results.
    """
    results = []
    
    # We evaluate all fields present in Ground Truth (expected fields)
    for field_name, expected_value in ground_truth_fields.items():
        predicted_value = extracted_fields.get(field_name)
        
        correct = False
        if predicted_value is not None:
            correct = compare_field_values(expected_value, predicted_value)
            
        results.append({
            "field": field_name,
            "expected": expected_value,
            "predicted": predicted_value if predicted_value is not None else "[MISSING]",
            "correct": correct
        })
        
    return results

def compare_multiple_products(
    ground_truth_dict: Dict[str, Any],
    extracted_products_dict: Dict[str, Dict[str, str]]
) -> Dict[str, Any]:
    """
    Compares multiple products and fields.
    ground_truth_dict is keyed by product_id:
        { "P001": { "product_id": "P001", "fields": { "price": "59999", ... } } }
    extracted_products_dict is keyed by product_id:
        { "P001": { "price": "59999", ... } }
    """
    comparisons = {}
    total_expected_fields = 0
    correct_fields = 0
    
    for prod_id, gt_entry in ground_truth_dict.items():
        gt_fields = gt_entry.get("fields", {})
        ext_fields = extracted_products_dict.get(prod_id, {})
        
        prod_comparisons = compare_product_fields(gt_fields, ext_fields)
        
        comparisons[prod_id] = {
            "product_id": prod_id,
            "fields": prod_comparisons
        }
        
        # Aggregate metrics
        for comp in prod_comparisons:
            total_expected_fields += 1
            if comp["correct"]:
                correct_fields += 1
                
    accuracy = (correct_fields / total_expected_fields) * 100 if total_expected_fields > 0 else 0.0
    
    return {
        "success": True,
        "comparisons": comparisons,
        "summary": {
            "total_products_evaluated": len(ground_truth_dict),
            "total_fields": total_expected_fields,
            "correct_fields": correct_fields,
            "accuracy_percentage": round(accuracy, 2)
        }
    }

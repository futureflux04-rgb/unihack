def calculate_precision(true_positives: int, false_positives: int) -> float:
    """
    Calculates precision as: (TP / (TP + FP)) * 100
    Handles zero-division safely. Returns percentage as float.
    """
    total = true_positives + false_positives
    if total <= 0:
        return 0.0
    return float(round((true_positives / total) * 100, 2))

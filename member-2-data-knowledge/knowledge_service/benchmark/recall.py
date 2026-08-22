def calculate_recall(true_positives: int, false_negatives: int) -> float:
    """
    Calculates recall as: (TP / (TP + FN)) * 100
    Handles zero-division safely. Returns percentage as float.
    """
    total = true_positives + false_negatives
    if total <= 0:
        return 0.0
    return float(round((true_positives / total) * 100, 2))

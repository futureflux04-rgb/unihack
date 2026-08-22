def calculate_accuracy(correct_fields: int, total_fields: int) -> float:
    """
    Calculates accuracy as: (correct fields / total fields) * 100
    Handles zero-division safely. Returns percentage as float.
    """
    if total_fields <= 0:
        return 0.0
    return float(round((correct_fields / total_fields) * 100, 2))

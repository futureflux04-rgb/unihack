def calculate_time_saved(manual_time: float, ai_time: float) -> float:
    """
    Calculates time saved percentage using the formula:
    ((manual_time - ai_time) / manual_time) * 100
    Handles zero-division and negative values safely.
    """
    if manual_time <= 0:
        return 0.0
    saved = ((manual_time - ai_time) / manual_time) * 100
    # Bound to a max of 100% and min of 0% (if AI time took longer than manual)
    return float(round(max(0.0, min(100.0, saved)), 2))

def calculate_auto_approval_rate(auto_approved_fields: int, total_fields: int) -> float:
    """
    Calculates auto approval rate as: (auto-approved fields / total fields) * 100
    Handles zero-division safely. Returns percentage as float.
    """
    if total_fields <= 0:
        return 0.0
    return float(round((auto_approved_fields / total_fields) * 100, 2))

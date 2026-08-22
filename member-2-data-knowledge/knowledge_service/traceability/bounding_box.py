from typing import Dict, Tuple, Optional

def validate_bbox(x1: float, y1: float, x2: float, y2: float, check_normalized: bool = False) -> bool:
    """
    Validates whether the bounding box coordinates are mathematically sound.
    If check_normalized is True, it ensures that all coordinates lie within the [0.0, 1.0] range.
    """
    try:
        # Check if coordinates are floats/ints
        coords = [float(c) for c in (x1, y1, x2, y2)]
        x1, y1, x2, y2 = coords
    except (ValueError, TypeError):
        return False

    # Check bounds order
    if x1 > x2 or y1 > y2:
        return False

    # Check normalization constraints if requested
    if check_normalized:
        for c in coords:
            if not (0.0 <= c <= 1.0):
                return False

    return True

def create_bbox(x1: float, y1: float, x2: float, y2: float, check_normalized: bool = False) -> Dict[str, float]:
    """
    Creates a validated bounding box dictionary. Raises ValueError if invalid.
    """
    if not validate_bbox(x1, y1, x2, y2, check_normalized):
        raise ValueError(f"Invalid bounding box coordinates: x1={x1}, y1={y1}, x2={x2}, y2={y2}")
    
    return {
        "x1": float(x1),
        "y1": float(y1),
        "x2": float(x2),
        "y2": float(y2)
    }

def normalize_bbox(
    x1: float, y1: float, x2: float, y2: float, 
    width: float, height: float
) -> Dict[str, float]:
    """
    Converts pixel coordinates to normalized [0.0, 1.0] range based on target image/page width and height.
    """
    if width <= 0 or height <= 0:
        raise ValueError(f"Width and height must be greater than zero. Provided: width={width}, height={height}")
        
    nx1 = x1 / width
    ny1 = y1 / height
    nx2 = x2 / width
    ny2 = y2 / height
    
    # Clip coordinates to 0.0-1.0 to handle minor boundary overflows
    nx1 = max(0.0, min(1.0, nx1))
    ny1 = max(0.0, min(1.0, ny1))
    nx2 = max(0.0, min(1.0, nx2))
    ny2 = max(0.0, min(1.0, ny2))
    
    return create_bbox(nx1, ny1, nx2, ny2, check_normalized=True)

from typing import Set, Dict, Any

VALID_RELATIONSHIPS: Set[str] = {
    "BELONGS_TO",
    "MANUFACTURED_BY",
    "HAS_SPECIFICATION",
    "COMPATIBLE_WITH",
    "RELATED_TO"
}

def validate_relationship_type(relation: str) -> bool:
    """
    Checks if a given relationship type is valid.
    """
    return relation in VALID_RELATIONSHIPS

def build_relationship_attrs(relation: str, metadata: Dict[str, Any] | None = None) -> Dict[str, Any]:
    """
    Returns edge attributes for the relationship. Raises ValueError if relation is invalid.
    """
    if not validate_relationship_type(relation):
        raise ValueError(
            f"Invalid relationship type: {relation}. "
            f"Supported relationship types are: {', '.join(VALID_RELATIONSHIPS)}"
        )
        
    attrs = {"relation": relation}
    if metadata:
        attrs.update(metadata)
    return attrs

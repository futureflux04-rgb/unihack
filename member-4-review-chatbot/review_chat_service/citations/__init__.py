"""
Citations Package — Source citation tracking, coordinate bounding boxes & formatting
"""
from .source_citation import Citation, SourceEvidence, BoundingBox
from .citation_formatter import format_citations_in_text, parse_citation_tags

__all__ = [
    "Citation",
    "SourceEvidence",
    "BoundingBox",
    "format_citations_in_text",
    "parse_citation_tags"
]

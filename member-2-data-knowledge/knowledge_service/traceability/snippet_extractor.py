import re
from typing import Optional

def extract_snippet(source_text: Optional[str], target_value: Optional[str], context_chars: int = 100) -> str:
    """
    Extracts the relevant text around target_value within source_text.
    If target_value is not found, returns a safe fallback message or empty string instead of raising an error.
    First tries to extract the full line containing the target. If the line is short, includes context_chars around it.
    """
    if not source_text or not target_value:
        return ""

    source_text_str = str(source_text)
    target_value_str = str(target_value)

    # Clean target_value for a regex/search
    if not target_value_str.strip():
        return source_text_str[:context_chars]

    # Find the target index case-insensitively
    match = re.search(re.escape(target_value_str), source_text_str, re.IGNORECASE)
    if not match:
        # Fallback: target not found, return first context_chars
        return source_text_str[:context_chars]

    start_idx, end_idx = match.span()

    # Find line boundaries containing the match
    start_line = source_text_str.rfind('\n', 0, start_idx) + 1
    end_line = source_text_str.find('\n', end_idx)
    if end_line == -1:
        end_line = len(source_text_str)

    line = source_text_str[start_line:end_line].strip()

    # If the line contains the target and is reasonably long, return it
    if line:
        return line

    # Otherwise, return characters within context_chars window
    left_bound = max(0, start_idx - context_chars)
    right_bound = min(len(source_text_str), end_idx + context_chars)
    
    snippet = source_text_str[left_bound:right_bound]
    if left_bound > 0:
        snippet = "..." + snippet
    if right_bound < len(source_text_str):
        snippet = snippet + "..."
        
    return snippet.strip()

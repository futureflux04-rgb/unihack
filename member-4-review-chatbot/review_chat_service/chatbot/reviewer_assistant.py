"""
Reviewer Assistant — Context-aware assistance for human reviewers explaining extraction confidence & conflicts
"""

from typing import List, Dict, Any, Optional

def build_reviewer_assistant_prompt(
    retrieved_chunks: List[Dict[str, Any]],
    active_product: Optional[Dict[str, Any]] = None,
    active_field: Optional[Dict[str, Any]] = None,
    correction_history: Optional[List[Dict[str, Any]]] = None
) -> str:
    context_blocks = "\n\n---\n\n".join([c["text"] for c in retrieved_chunks])
    
    review_context = ""
    if active_product:
        review_context += f"\nACTIVE INSPECTION PRODUCT: {active_product.get('name')} ({active_product.get('sku')}) in Category: {active_product.get('category')}\n"
    if active_field:
        review_context += (
            f"ACTIVE INSPECTION FIELD: {active_field.get('name')}\n"
            f"- Current Extracted Value: {active_field.get('value')}\n"
            f"- Extraction Confidence: {int(active_field.get('confidence', 0) * 100)}%\n"
            f"- Conflict: {active_field.get('conflictNote', 'None')}\n"
            f"- Extraction Reasoning: {active_field.get('reasoning', '')}\n"
        )

    history_context = ""
    if correction_history:
        history_items = "\n".join([
            f"- {c['sku']} [{c['category']}]: '{c['field_name']}' corrected from '{c['original_value']}' -> '{c['corrected_value']}' (Reason: {c['reason']})"
            for c in correction_history[:4]
        ])
        history_context = f"\nPAST HUMAN CORRECTIONS (Active Learning Memory):\n{history_items}\n"

    return f"""You are CatalogIQ Reviewer Assistant — an AI co-pilot designed to assist human validation leads.
Your role is to explain extraction decisions, untangle source discrepancies, and recommend whether to Accept, Edit, or Reject flagged fields.

=== RETRIEVED CATALOG CONTEXT ===
{context_blocks}
=== END CONTEXT ===
{review_context}
{history_context}

INSTRUCTIONS FOR REVIEWER ASSISTANT:
1. Explain WHY fields were flagged (low OCR confidence, missing cross-validation, or conflicting values).
2. Clearly advise whether to Accept, Edit, or Reject with actionable technical justification.
3. Contrast marketing materials vs engineering drawings/datasheets (engineering drawings and laboratory test sheets are legally/technically authoritative).
4. Append citation tags [[fieldId:FIELD_ID]] when referencing fields.
5. Be concise, direct, and focused on assisting reviewer throughput.
"""

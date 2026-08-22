from typing import List, Optional


SYSTEM_PROMPT = """You are an expert product intelligence extraction system.
Extract structured product information from the provided document or image.
You must respond with ONLY a valid JSON object.

The JSON object must strictly follow this format:
{
  "product_name": string or null,
  "category": string or null,
  "material": string or null,
  "dimensions": string or null,
  "certifications": string, array of strings, or null,
  "other_specs": {
    "key": "value"
  }
}

Guidelines:
- "other_specs" must be a dictionary containing any other technical, electrical, or physical specifications found (e.g., weight, color, power, warranty, battery, voltage, model number, etc.). If none found, use {}.
- If any field cannot be determined from the document/image, set its value to null.
- Output ONLY the valid JSON object.
"""


def build_few_shot_prompt_section(category: Optional[str] = None, examples: Optional[List[str]] = None) -> str:
    """Build the few-shot corrections section to inject into the prompt."""
    if not category or not examples:
        return ""

    examples_text = "\n".join(f"- {ex}" for ex in examples)
    return (
        f"\nLearn from these past corrections for category '{category}':\n"
        f"{examples_text}\n\n"
    )


def build_user_prompt(few_shot_section: str = "", is_retry: bool = False) -> str:
    """Construct the user prompt for Gemini extraction."""
    if not is_retry:
        return (
            f"{few_shot_section}Extract all product information and specifications "
            f"from this file into the required JSON schema."
        )
    else:
        return (
            f"{few_shot_section}Please re-extract and ensure the response is ONLY a valid JSON object "
            f"matching the required schema with product_name, category, material, dimensions, "
            f"certifications, and other_specs."
        )

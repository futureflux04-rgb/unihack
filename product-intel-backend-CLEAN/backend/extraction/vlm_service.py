import json
import os
from pathlib import Path
from typing import Any, Dict, Optional

from dotenv import load_dotenv
from google import genai
from google.genai import types

from backend.extraction.prompt_manager import (
    SYSTEM_PROMPT,
    build_user_prompt,
)

load_dotenv()

CANDIDATE_MODELS = [
    "gemini-2.0-flash",
    "gemini-2.5-flash",
    "gemini-3.6-flash",
    "gemini-flash-latest",
]


def get_mime_type(file_path: Path, file_type: str) -> str:
    """Determine MIME type for Gemini vision/document input."""
    ext = file_path.suffix.lower()
    normalized_type = file_type.lower()

    if ext == ".pdf" or normalized_type == "pdf":
        return "application/pdf"
    elif ext == ".png":
        return "image/png"
    elif ext in [".jpg", ".jpeg"]:
        return "image/jpeg"
    elif ext == ".webp":
        return "image/webp"
    elif ext == ".gif":
        return "image/gif"

    if normalized_type == "image":
        return "image/jpeg"
    return "application/pdf"


def parse_json_from_response(text: str) -> Dict[str, Any]:
    """Clean and parse JSON from Gemini API response."""
    cleaned = text.strip()

    # Strip markdown code fences if present
    if cleaned.startswith("```"):
        lines = cleaned.splitlines()
        if lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].startswith("```"):
            lines = lines[:-1]
        cleaned = "\n".join(lines).strip()

    # Extract JSON object substring if surrounded by extra text
    start_idx = cleaned.find("{")
    end_idx = cleaned.rfind("}")
    if start_idx != -1 and end_idx != -1 and end_idx > start_idx:
        cleaned = cleaned[start_idx : end_idx + 1]

    return json.loads(cleaned)


def extract_with_gemini(
    file_path: Path,
    file_type: str,
    category: Optional[str] = None,
    few_shot_section: str = "",
) -> Dict[str, Any]:
    """
    Execute VLM extraction on a file using Google GenAI SDK (google.genai).
    """
    api_key = (
        os.getenv("GEMINI_API_KEY")
        or os.getenv("GOOGLE_API_KEY")
        or os.getenv("ANTHROPIC_API_KEY")
    )
    if not api_key:
        return {"error": "GEMINI_API_KEY is not set in environment or .env file."}

    try:
        with open(file_path, "rb") as f:
            file_bytes = f.read()
    except Exception as e:
        return {"error": f"Failed to read file from disk: {str(e)}"}

    mime_type = get_mime_type(file_path, file_type)

    try:
        client = genai.Client(api_key=api_key)
    except Exception as e:
        return {"error": f"Failed to configure Gemini API client: {str(e)}"}

    last_error = None
    for model_name in CANDIDATE_MODELS:
        try:
            for attempt in range(2):
                try:
                    prompt_instruction = build_user_prompt(
                        few_shot_section=few_shot_section,
                        is_retry=(attempt > 0),
                    )

                    part = types.Part.from_bytes(
                        data=file_bytes,
                        mime_type=mime_type,
                    )

                    response = client.models.generate_content(
                        model=model_name,
                        contents=[part, prompt_instruction],
                        config=types.GenerateContentConfig(
                            system_instruction=SYSTEM_PROMPT,
                            response_mime_type="application/json",
                        ),
                    )

                    response_text = response.text if response and hasattr(response, "text") else ""

                    if not response_text:
                        raise ValueError("Empty response received from Gemini API.")

                    result = parse_json_from_response(response_text)

                    return {
                        "product_name": result.get("product_name"),
                        "category": result.get("category") or category,
                        "material": result.get("material"),
                        "dimensions": result.get("dimensions"),
                        "certifications": result.get("certifications"),
                        "other_specs": result.get("other_specs", {}),
                    }

                except json.JSONDecodeError as jde:
                    last_error = f"Invalid JSON received from Gemini API: {str(jde)}"
                    continue
                except Exception as e:
                    last_error = f"Gemini extraction error ({model_name}): {str(e)}"
                    if "not found" in str(e).lower() or "404" in str(e):
                        break
                    continue

        except Exception as e:
            last_error = f"Failed to call model {model_name}: {str(e)}"
            continue

    return {
        "error": f"Failed to extract structured product information: {last_error}"
    }

from pathlib import Path
from typing import Any, Dict, Optional

from backend.active_learning.learner import get_few_shot_examples
from backend.extraction.prompt_manager import build_few_shot_prompt_section
from backend.extraction.vlm_service import extract_with_gemini
from backend.ingestion import find_uploaded_file
from backend.ingestion.csv_processor import parse_csv_file
from backend.ingestion.excel_processor import parse_excel_file


def extract_product_fields(
    file_id: str,
    file_type: str,
    category: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Extract structured product intelligence fields from an uploaded file.
    Orchestrates CSV parsing, Excel parsing, and Gemini VLM extraction with active learning few-shot examples.

    Parameters:
        file_id (str): The identifier / prefix of the uploaded file in /uploads.
        file_type (str): The file type ('pdf', 'image', 'csv', 'excel').
        category (Optional[str]): Optional product category for few-shot correction retrieval.

    Returns:
        dict: Structured product data or an error dictionary.
    """
    file_path = find_uploaded_file(file_id)
    if not file_path:
        return {"error": f"File with ID '{file_id}' not found in uploads folder."}

    norm_type = file_type.lower().strip()

    # Handle CSV extraction
    if norm_type == "csv":
        try:
            csv_result = parse_csv_file(file_path)
            if category and not csv_result.get("category"):
                csv_result["category"] = category
            return csv_result
        except Exception as e:
            return {"error": f"Failed to parse CSV file: {str(e)}"}

    # Handle Excel extraction (stub)
    if norm_type in ["excel", "xlsx", "xls"]:
        try:
            excel_result = parse_excel_file(file_path)
            if category and not excel_result.get("category"):
                excel_result["category"] = category
            return excel_result
        except Exception as e:
            return {"error": f"Failed to parse Excel file: {str(e)}"}

    # Retrieve few-shot correction examples for PDF / Image vision extraction
    few_shot_section = ""
    if category:
        examples = get_few_shot_examples(category)
        few_shot_section = build_few_shot_prompt_section(category, examples)

    # Handle PDF / Image extraction via Gemini VLM
    return extract_with_gemini(
        file_path=file_path,
        file_type=norm_type,
        category=category,
        few_shot_section=few_shot_section,
    )

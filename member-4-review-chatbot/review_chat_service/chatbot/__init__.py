"""
Chatbot Package — Dual-mode Conversational Engine (Catalog Q&A + Reviewer Assistant)
"""
from .catalog_qa import build_catalog_qa_prompt
from .reviewer_assistant import build_reviewer_assistant_prompt
from .chatbot import ChatbotEngine, chatbot_engine

__all__ = [
    "build_catalog_qa_prompt",
    "build_reviewer_assistant_prompt",
    "ChatbotEngine",
    "chatbot_engine"
]

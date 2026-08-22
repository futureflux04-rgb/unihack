"""
Chatbot Routes — Endpoints for Catalog Q&A and Reviewer Assistant RAG chat completions & streaming
"""

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any

from ..chatbot.chatbot import chatbot_engine

router = APIRouter(prefix="/api/chat", tags=["AI Chatbot"])

class ChatMessagePayload(BaseModel):
    role: str  # user, assistant, system
    content: str

class ChatRequest(BaseModel):
    query: str
    mode: str = "qa"  # qa or reviewer
    history: Optional[List[ChatMessagePayload]] = None
    active_product: Optional[Dict[str, Any]] = None
    active_field: Optional[Dict[str, Any]] = None
    top_k: int = 5

SUGGESTIONS_MAP = {
    "qa": [
        "🤖 What is the payload and reach radius of Cobot SKU-6604?",
        "⚡ What is the input voltage range of Motor Controller SKU-4821?",
        "💧 Which products in the catalog have IP67 or IP69K waterproof ratings?",
        "⚠️ Show me all fields with conflicts across multiple sources",
        "🛡️ What is the ATEX hazardous zone rating for the flame detector (SKU-1845)?",
        "🔋 What is the peak conversion efficiency of Solar Inverter SKU-3407?",
        "🧪 What is the internal surface finish of the Sanitary Filter Housing (SKU-7782)?",
        "⚙️ What is the peak dynamic force and seal material of Actuator SKU-5120?"
    ],
    "reviewer": [
        "🎯 Why was the Cobot payload flagged for human review?",
        "⚡ Explain the conflict between PDF and CSV on Motor Controller voltage",
        "🧪 Should I accept or edit the Sanitary Filter surface finish roughness?",
        "🛡️ Explain the ATEX Zone 1/21 vs Zone 2 discrepancy for SKU-1845",
        "💡 Why does the LED Strip luminous flux have a 27% confidence score?",
        "⚙️ Should we approve NBR or FKM Viton seals for Actuator SKU-5120?",
        "🪄 Which flagged fields can safely be auto-resolved with high confidence?",
        "📊 Summarize all human corrections logged this session for active learning"
    ]
}

@router.post("/completions")
async def chat_completions(req: ChatRequest):
    """
    Standard non-streaming RAG conversational completion with clickable citation resolution.
    """
    history_dicts = [{"role": m.role, "content": m.content} for m in req.history] if req.history else None
    
    result = await chatbot_engine.generate_response(
        query=req.query,
        mode=req.mode,
        history=history_dicts,
        active_product=req.active_product,
        active_field=req.active_field,
        top_k=req.top_k
    )
    return {
        "status": "success",
        "data": result
    }

@router.post("/stream")
async def chat_stream(req: ChatRequest):
    """
    Real-time Server-Sent Events (SSE) token streaming via Groq Llama 3.3 70B.
    """
    history_dicts = [{"role": m.role, "content": m.content} for m in req.history] if req.history else None

    return StreamingResponse(
        chatbot_engine.stream_response(
            query=req.query,
            mode=req.mode,
            history=history_dicts,
            active_product=req.active_product,
            active_field=req.active_field,
            top_k=req.top_k
        ),
        media_type="text/event-stream"
    )

@router.get("/suggestions")
def get_chat_suggestions(mode: str = "qa"):
    """
    Returns curated suggestion prompts for the specified mode.
    """
    return {
        "status": "success",
        "mode": mode,
        "suggestions": SUGGESTIONS_MAP.get(mode, SUGGESTIONS_MAP["qa"])
    }

"""
Chatbot Engine — RAG retrieval orchestration, Groq LLM streaming, and citation tag resolution
"""

import json
import httpx
from typing import List, Dict, Any, Optional, AsyncGenerator
from ..config import settings
from ..rag.retriever import retriever
from ..citations.citation_formatter import parse_citation_tags
from .catalog_qa import build_catalog_qa_prompt
from .reviewer_assistant import build_reviewer_assistant_prompt
from ..review.correction import get_correction_history

class ChatbotEngine:
    def __init__(self):
        self.api_key = settings.GROQ_API_KEY
        self.model = settings.GROQ_MODEL
        self.endpoint = settings.GROQ_API_URL

    async def generate_response(
        self,
        query: str,
        mode: str = "qa",
        history: Optional[List[Dict[str, str]]] = None,
        active_product: Optional[Dict[str, Any]] = None,
        active_field: Optional[Dict[str, Any]] = None,
        top_k: int = 5
    ) -> Dict[str, Any]:
        """
        Executes non-streaming completion with RAG retrieval and citation extraction.
        """
        # Retrieve context
        product_filter = active_product.get("id") if (mode == "reviewer" and active_product) else None
        chunks = retriever.retrieve(query, top_k=top_k, product_filter=product_filter)

        # Build prompt
        if mode == "reviewer":
            corrections = get_correction_history(active_product.get("category", "") if active_product else "")
            system_prompt = build_reviewer_assistant_prompt(chunks, active_product, active_field, corrections)
        else:
            system_prompt = build_catalog_qa_prompt(chunks)

        messages = [{"role": "system", "content": system_prompt}]
        if history:
            messages.extend(history[-10:])
        messages.append({"role": "user", "content": query})

        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": 0.3,
            "max_tokens": 800,
            "stream": False
        }

        try:
            async with httpx.AsyncClient(timeout=25.0) as client:
                resp = await client.post(self.endpoint, headers=headers, json=payload)
                if resp.status_code != 200:
                    raise Exception(f"Groq API Error {resp.status_code}: {resp.text}")
                data = resp.json()
                raw_content = data["choices"][0]["message"]["content"]
        except Exception as e:
            raw_content = f"I retrieved the catalog context but encountered an API communication error: {str(e)}"

        clean_text, citations = parse_citation_tags(raw_content)

        return {
            "mode": mode,
            "text": clean_text,
            "citations": citations,
            "model": self.model,
            "retrieved_chunks_count": len(chunks)
        }

    async def stream_response(
        self,
        query: str,
        mode: str = "qa",
        history: Optional[List[Dict[str, str]]] = None,
        active_product: Optional[Dict[str, Any]] = None,
        active_field: Optional[Dict[str, Any]] = None,
        top_k: int = 5
    ) -> AsyncGenerator[str, None]:
        """
        Yields Server-Sent Events (SSE) data chunks for real-time token streaming.
        """
        chunks = retriever.retrieve(query, top_k=top_k)
        
        if mode == "reviewer":
            corrections = get_correction_history(active_product.get("category", "") if active_product else "")
            system_prompt = build_reviewer_assistant_prompt(chunks, active_product, active_field, corrections)
        else:
            system_prompt = build_catalog_qa_prompt(chunks)

        messages = [{"role": "system", "content": system_prompt}]
        if history:
            messages.extend(history[-10:])
        messages.append({"role": "user", "content": query})

        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": 0.3,
            "max_tokens": 800,
            "stream": True
        }

        full_content = ""

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                async with client.stream("POST", self.endpoint, headers=headers, json=payload) as resp:
                    async for line in resp.aiter_lines():
                        if not line.startswith("data: "):
                            continue
                        data_str = line[6:].strip()
                        if data_str == "[DONE]":
                            break
                        try:
                            json_obj = json.loads(data_str)
                            token = json_obj["choices"][0]["delta"].get("content", "")
                            if token:
                                full_content += token
                                yield f"data: {json.dumps({'token': token})}\n\n"
                        except Exception:
                            continue
        except Exception as e:
            yield f"data: {json.dumps({'token': f' [Error: {str(e)}]' })}\n\n"

        # Final citation resolution event
        clean_text, citations = parse_citation_tags(full_content)
        yield f"data: {json.dumps({'done': True, 'text': clean_text, 'citations': citations})}\n\n"

chatbot_engine = ChatbotEngine()

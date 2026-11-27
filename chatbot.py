from pathlib import Path

from rag_engine import RAGEngine


BASE_DIR = Path(__file__).resolve().parent
KNOWLEDGE_BASE_PATH = BASE_DIR / "data" / "knowledge_base.json"


class RAGChatbot:
    """Small chatbot interface backed by the application's RAG engine."""

    def __init__(self, rag_engine: RAGEngine | None = None):
        self.rag = rag_engine or RAGEngine(KNOWLEDGE_BASE_PATH)

    def ask(self, question: str) -> dict:
        """Return a grounded answer and its supporting sources."""
        result = self.rag.generate_response(question, top_k=4)

        return {
            "reply": result["response"],
            "sources": result.get("sources", []),
            "category": result.get("category", "unknown"),
            "confidence": result.get("confidence"),
            "matched": result.get("matched", False),
            "mode": result.get("mode", "retrieval_fallback"),
        }

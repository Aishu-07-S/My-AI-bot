from google import genai
from google.genai import types
from rag_engine import RAGEngine


class RAGChatbot:
    def __init__(self, rag_engine: RAGEngine | None = None, model: str = "gemini-2.5-flash"):
        self.client = genai.Client()
        self.model = model
        self.rag = rag_engine or RAGEngine()

    def ask(self, question: str) -> dict:
        retrieved = self.rag.retrieve(question, top_k=4)

        if retrieved:
            context_block = "\n\n".join(
                f"[{item['source']}]\n{item['text']}" for item in retrieved
            )
            sources = list(dict.fromkeys(item["source"] for item in retrieved))
        else:
            context_block = "No documents found in the knowledge base."
            sources = []

        prompt = (
            "Answer the user's question using ONLY the provided context. "
            "If the context does not contain enough information, clearly state that you don't have "
            "that information in the knowledge base.\n\n"
            f"Context:\n{context_block}\n\n"
            f"Question:\n{question}"
        )

        response = self.client.models.generate_content(
            model=self.model,
            contents=prompt,
            config=types.GenerateContentConfig(temperature=0.2),
        )

        return {
            "reply": response.text or "Sorry, I couldn't generate a response.",
            "sources": sources,
        }
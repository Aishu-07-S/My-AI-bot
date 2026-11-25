import json
import os
from pathlib import Path
import numpy as np
from google import genai
from pypdf import PdfReader


class RAGEngine:
    def __init__(self, base_dir: str = "."):
        self.base_dir = Path(base_dir)
        self.client = genai.Client()  # Reads GEMINI_API_KEY from environment
        self.embedding_model = "gemini-embedding-001"
        self.chunks: list[dict] = []
        self.embeddings: np.ndarray | None = None
        self._build_index()

    def _chunk_text(self, text: str, source: str, chunk_size: int = 700, overlap: int = 120):
        cleaned = " ".join(text.split())
        if not cleaned:
            return
        start = 0
        while start < len(cleaned):
            end = start + chunk_size
            piece = cleaned[start:end].strip()
            if piece:
                self.chunks.append({"source": source, "text": piece})
            start += max(1, chunk_size - overlap)

    def _load_documents(self):
        self.chunks = []

        # 1. Load data/knowledge_base.json if present
        json_path = self.base_dir / "data" / "knowledge_base.json"
        if json_path.exists():
            with open(json_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, list):
                for idx, item in enumerate(data):
                    text = json.dumps(item, ensure_ascii=False) if isinstance(item, dict) else str(item)
                    self._chunk_text(text, source=f"data/knowledge_base.json#{idx}")
            elif isinstance(data, dict):
                for key, val in data.items():
                    self._chunk_text(f"{key}: {val}", source=f"data/knowledge_base.json#{key}")

        # 2. Load files from knowlwdge_base (or knowledge_base)
        for folder_name in ("knowlwdge_base", "knowledge_base"):
            kb_dir = self.base_dir / folder_name
            if not kb_dir.exists():
                continue
            for file_path in kb_dir.rglob("*"):
                if not file_path.is_file():
                    continue
                rel_name = str(file_path.relative_to(self.base_dir))
                if file_path.suffix.lower() == ".txt":
                    content = file_path.read_text(encoding="utf-8", errors="ignore")
                    self._chunk_text(content, source=rel_name)
                elif file_path.suffix.lower() == ".pdf":
                    reader = PdfReader(str(file_path))
                    pages_text = "\n".join(page.extract_text() or "" for page in reader.pages)
                    self._chunk_text(pages_text, source=rel_name)

    def _embed_texts(self, texts: list[str]) -> np.ndarray:
        if not texts:
            return np.empty((0, 0), dtype=np.float32)
        vectors = []
        # Batch in groups of 50 to stay well within request limits
        for i in range(0, len(texts), 50):
            batch = texts[i : i + 50]
            res = self.client.models.embed_content(
                model=self.embedding_model,
                contents=batch,
            )
            for emb in res.embeddings:
                vectors.append(np.array(emb.values, dtype=np.float32))
        return np.vstack(vectors)

    def _build_index(self):
        self._load_documents()
        if self.chunks:
            self.embeddings = self._embed_texts([c["text"] for c in self.chunks])

    def retrieve(self, query: str, top_k: int = 4) -> list[dict]:
        if not self.chunks or self.embeddings is None or len(self.embeddings) == 0:
            return []

        q_res = self.client.models.embed_content(
            model=self.embedding_model,
            contents=query,
        )
        q_vec = np.array(q_res.embeddings[0].values, dtype=np.float32)

        doc_norms = np.linalg.norm(self.embeddings, axis=1) + 1e-10
        q_norm = np.linalg.norm(q_vec) + 1e-10
        scores = (self.embeddings @ q_vec) / (doc_norms * q_norm)

        top_indices = np.argsort(scores)[::-1][:top_k]
        return [
            {
                "source": self.chunks[idx]["source"],
                "text": self.chunks[idx]["text"],
                "score": float(scores[idx]),
            }
            for idx in top_indices
        ]
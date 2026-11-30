
import logging
import os
import threading
from pathlib import Path

from flask import Flask, jsonify, render_template, request
from rag_engine import RAGEngine


BASE_DIR = Path(__file__).resolve().parent
KB_PATH = BASE_DIR / "data" / "knowledge_base.json"


app = Flask(
    __name__,
    static_folder="statics",
    static_url_path="/static",
)

app.logger.setLevel(logging.INFO)


# Lazy initialization: Gemini starts only when the first chat request arrives.
rag = None
rag_lock = threading.Lock()


def get_rag():
    global rag

    if rag is None:
        with rag_lock:
            if rag is None:
                app.logger.info("Initializing MY BOT ASSISTANT...")
                rag = RAGEngine(KB_PATH)
                app.logger.info("MY BOT ASSISTANT initialized successfully.")

    return rag


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/health")
def health():
    return jsonify({
        "status": "healthy",
        "service": "MY BOT ASSISTANT",
        "retrieval": "Gemini Embeddings",
        "model": os.getenv(
            "EMBEDDING_MODEL",
            "gemini-embedding-001"
        ),
        "message": "Application is running"
    }), 200


@app.route("/api/chat", methods=["POST"])
def chat():
    try:
        data = request.get_json(silent=True) or {}

        message = data.get("message", "").strip()

        if not message:
            return jsonify({
                "error": "Please enter a message."
            }), 400

        top_k = data.get("top_k", 3)

        try:
            top_k = max(1, min(int(top_k), 5))
        except (TypeError, ValueError):
            top_k = 3

        engine = get_rag()

        result = engine.generate_response(
            message,
            top_k=top_k
        )

        return jsonify(result)

    except Exception:
        app.logger.exception("Chat request failed")

        return jsonify({
            "error": (
                "MY BOT ASSISTANT is temporarily unable "
                "to respond. Please try again."
            )
        }), 500


if __name__ == "__main__":
    port = int(os.getenv("PORT", "5000"))

    app.run(
        host="0.0.0.0",
        port=port,
        debug=False
    )

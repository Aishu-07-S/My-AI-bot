
import logging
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


# Initialize RAG engine once when application starts
rag = RAGEngine(KB_PATH)


@app.route("/")
def home():
    return render_template("index.html")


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

        result = rag.generate_response(
            message,
            top_k=top_k
        )

        return jsonify(result)

    except Exception as error:
        app.logger.exception("Chat request failed")

        return jsonify({
            "error": "Nova AI is temporarily unable to respond. Please try again."
        }), 500



@app.route("/health")
def health():

    return jsonify({

        "status": "healthy",

        "service": "My Bot Assistant",

        "retrieval": "Sentence Transformers",

        "model": "all-MiniLM-L6-v2",

        "documents_count": len(rag.documents)

    })


if __name__ == "__main__":
    import os

    port = int(os.getenv("PORT") or "5000")

    app.run(
        host="0.0.0.0",
        port=port,
        debug=False
    )

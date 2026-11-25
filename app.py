import os
from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request
from chatbot import RAGChatbot

load_dotenv()

app = Flask(
    __name__,
    static_folder="statics",
    template_folder="templates",
)

bot = RAGChatbot()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    message = (data.get("message") or "").strip()
    if not message:
        return jsonify({"error": "Message cannot be empty."}), 400

    try:
        result = bot.ask(message)
        return jsonify(result)
    except Exception as exc:
        return jsonify({"error": f"Failed to process request: {exc}"}), 500


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
# MY BOT ASSISTANT – Generative RAG Chatbot

An AI-powered conversational chatbot built using Python, Flask, Google Gemini and Retrieval-Augmented Generation (RAG).

🌐 **Live Demo:** https://my-ai-bot-ga0h.onrender.com

## About the Project

MY BOT ASSISTANT is a Generative AI chatbot that retrieves relevant information from a custom knowledge base and uses Google Gemini to generate meaningful, context-aware responses.

It combines semantic search and generative AI to provide answers grounded in the available knowledge base rather than relying entirely on general model knowledge.

## Features

- **Retrieval-Augmented Generation:** Retrieves relevant knowledge before generating responses.
- **Semantic Search:** Uses Gemini Embeddings to understand the meaning of user queries.
- **Cosine Similarity:** Identifies relevant knowledge base entries using NumPy.
- **Generative AI:** Uses Google Gemini to generate natural-language answers.
- **Context-Aware Responses:** Uses retrieved information as context for answer generation.
- **Source-Aware Retrieval:** Maintains source information associated with retrieved content.
- **Interactive Web Interface:** Provides a conversational chatbot experience.
- **Cloud Deployment:** Publicly accessible through Render.

## Technology Stack

| Component | Technology |
|---|---|
| Language | Python |
| Backend | Flask |
| Generative Model | Google Gemini |
| Embedding Model | Gemini Embedding API |
| Retrieval | NumPy, Cosine Similarity |
| Knowledge Base | JSON |
| Frontend | HTML, CSS, JavaScript |
| Cloud Platform | Render |
| Version Control | Git, GitHub |

## How It Works

The chatbot follows a Retrieval-Augmented Generation pipeline:

1. **Knowledge Base Loading:** Reads structured information from a JSON knowledge base.
2. **Document Embedding:** Converts knowledge base content into vector embeddings using Gemini.
3. **Query Embedding:** Converts the user's question into a vector representation.
4. **Similarity Matching:** Calculates cosine similarity between the query and stored document embeddings.
5. **Context Retrieval:** Selects the most relevant knowledge base entries.
6. **Response Generation:** Sends the retrieved context to Gemini to generate a natural-language response.
7. **Response Delivery:** Returns the answer to the user through the Flask application.

## System Architecture

```text
          USER
            |
            v
     CHAT INTERFACE
            |
            v
      FLASK BACKEND
            |
            v
       USER QUERY
            |
            v
    GEMINI EMBEDDINGS
            |
            v
   COSINE SIMILARITY
            |
            v
    KNOWLEDGE BASE
       (JSON)
            |
            v
    RETRIEVED CONTEXT
            |
            v
     GEMINI MODEL
            |
            v
   GENERATED RESPONSE
            |
            v
      CHAT INTERFACE
```

## Project Structure

```text
MY-BOT-ASSISTANT/
│
├── app.py
├── rag_engine.py
├── requirements.txt
│
├── data/
│   └── knowledge_base.json
│
├── templates/
│   └── index.html
│
├── statics/
│   ├── style.css
│   └── script.js
│
└── README.md
```

## Run Locally

### 1. Clone the repository

```bash
git clone https://github.com/Aishu-07-S/My-AI-bot.git

```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```env
GEMINI_API_KEY="actual_API_key"
GEMINI_MODEL=gemini-3.8-flash
EMBEDDING_MODEL=gemini-embedding-001
```

Never upload your actual API key to GitHub.

### 5. Run the application

```bash
python app.py
```

Open http://127.0.0.1:5000 in your browser.

## API Endpoints

| Endpoint | Method | Description |
|---|---|---|
| `/` | GET | Loads the chatbot interface |
| `/api/chat` | POST | Processes user queries and generates responses |
| `/health` | GET | Checks application health |

## Cloud Deployment

The application is deployed on **Render** using Flask and Gunicorn.

The deployment uses environment variables to configure Gemini API credentials and model settings.

🌐 **Try the Live Application:** https://my-ai-bot-ga0h.onrender.com

## Learning Outcomes

Through this project, I explored:

- Implementing a Retrieval-Augmented Generation pipeline.
- Understanding semantic search and vector embeddings.
- Integrating Google Gemini APIs with Python.
- Building REST API endpoints using Flask.
- Connecting backend functionality with a web-based interface.
- Managing API keys and environment variables.
- Deploying an AI-powered application on a cloud platform.

## Future Enhancements

- Expand the knowledge base with additional information.
- Support document uploads and multiple knowledge sources.
- Improve retrieval relevance and accuracy.
- Introduce conversation memory for multi-turn interactions.
- Explore additional cloud scalability options.

## Developed by

**Aishwarya S**

Aspiring Computer and Communication Engineering Student

Interested in exploring emerging technologies and building practical software solutions using AI and cloud computing.

---

If you find this project useful, feel free to explore the repository, try the live application and learn from the implementation.
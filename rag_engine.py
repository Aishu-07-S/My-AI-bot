
import json
import os
import re
from pathlib import Path
from google import genai
from google.genai import types
from dotenv import load_dotenv
load_dotenv()


import numpy as np


class RAGEngine:

    def __init__(
        self,
        knowledge_base_path,
        model_name="gemini-embedding-001",
        threshold=0.35
    ):

        self.knowledge_base_path = Path(knowledge_base_path)

        self.embedding_model = os.getenv(
            "EMBEDDING_MODEL",
            model_name
        )

        self.threshold = float(
            os.getenv("RAG_MIN_SCORE", threshold)
        )

        self.knowledge_base = []
        self.documents = []
        self.document_embeddings = None

        # Initialize Gemini API
        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            raise ValueError("GEMINI_API_KEY not found.")

        self.gemini_client = genai.Client(api_key=api_key)

        # Keep your existing generative model
        self.gemini_model = os.getenv(
            "GEMINI_MODEL",
            "gemini-3.8-flash"
        )

        print("Gemini Embeddings API initialized!")

        self.load_knowledge_base()
        self.build_index()

        print("MY BOT ASSISTANT RAG engine initialized successfully!")

    def get_embeddings(self, texts, task_type):
        if not texts:
            return np.empty((0, 0), dtype=np.float32)

        response = self.gemini_client.models.embed_content(
            model=self.embedding_model,
            contents=texts,
            config=types.EmbedContentConfig(
                task_type=task_type
            )
        )

        embeddings = np.array(
            [item.values for item in response.embeddings],
            dtype=np.float32
        )

        # Normalize vectors for cosine similarity
        norms = np.linalg.norm(
            embeddings,
            axis=1,
            keepdims=True
        )

        return embeddings / np.maximum(norms, 1e-12)

    # ----------------------------------
    # LOAD KNOWLEDGE BASE
    # ----------------------------------

    def load_knowledge_base(self):

        with open(
            self.knowledge_base_path,
            "r",
            encoding="utf-8"
        ) as file:

            self.knowledge_base = json.load(file)

        if not self.knowledge_base:
            raise ValueError("Knowledge base is empty.")

        print(
            f"Loaded {len(self.knowledge_base)} knowledge entries."
        )

    # ----------------------------------
    # CREATE DOCUMENT INDEX
    # ----------------------------------

    def build_index(self):

        self.documents = []
        texts = []

        for index, item in enumerate(self.knowledge_base):
            if isinstance(item, dict):
                question = item.get("question") or item.get("title") or f"Knowledge entry {index + 1}"
                answer = item.get("answer") or item.get("content") or ""
                category = item.get("category", "unknown")
                source = item.get("source") or {}
                variations = item.get("variations") or []
                if isinstance(variations, str):
                    variations = [variations]
            else:
                question = f"Knowledge entry {index + 1}"
                answer = str(item)
                category = "unknown"
                source = {}
                variations = []

            if not isinstance(source, dict):
                source = {"title": str(source)}

            document = {
                "id": item.get("id", index) if isinstance(item, dict) else index,
                "question": str(question),
                "answer": str(answer),
                "category": str(category),
                "source": source,
            }
            self.documents.append(document)

            searchable_text = " ".join(
                str(part) for part in [question, *variations, answer] if part
            )
            texts.append(searchable_text)

        if not self.documents:
            raise ValueError("Knowledge base contains no usable documents.")

        self.document_embeddings = self.get_embeddings(
            texts,
            task_type="RETRIEVAL_DOCUMENT"
        )


    # ----------------------------------
    # RETRIEVE RELEVANT DOCUMENTS
    # ----------------------------------

    def retrieve(self, user_query, top_k=3):

        if not isinstance(user_query, str) or not user_query.strip():
            return [], 0.0

        if self.document_embeddings is None or not self.documents:
            return [], 0.0

        query_embedding = self.get_embeddings(
            [user_query.strip()],
            task_type="RETRIEVAL_QUERY"
        )

        scores = np.dot(
            self.document_embeddings,
            query_embedding[0]
        )

        ranked_indices = np.argsort(scores)[::-1]

        results = []

        best_score = float(scores[ranked_indices[0]])

        for index in ranked_indices[:max(1, int(top_k))]:

            score = float(scores[index])

            if score < self.threshold:
                continue

            document = self.documents[index]

            results.append({

                "id": document["id"],

                "question": document["question"],

                "answer": document["answer"],

                "category": document["category"],

                "source": document["source"],

                "score": score

            })

        return results, best_score


    # ----------------------------------
    # GENERATE RESPONSE
    # ----------------------------------

    
    def generate_response(self, user_query, top_k=3):

        # Reply to greetings directly instead of searching the knowledge base.
        normalized_query = ""
        if isinstance(user_query, str):
            normalized_query = re.sub(r"[^\w]+", " ", user_query.lower()).strip()

        greeting_pattern = (
            r"(?:hi|hello|hey|hiya|howdy|greetings)(?: there)?"
            r"(?: how are you(?: doing)?)?"
            r"|good (?:morning|afternoon|evening|night)"
            r"|how are you(?: doing)?"
            r"|happy (?:new year|holidays|birthday)"
            r"|have a (?:great|good|nice) day"
            r"|(?:i )?wish(?:ing)? you (?:a )?(?:happy|wonderful|great|good|nice) "
            r"(?:day|weekend|new year|birthday)"
            r"|(?:i )?wish(?:ing)? you all the best"
            r"|best wishes"
        )

        if normalized_query and re.fullmatch(greeting_pattern, normalized_query):
            if normalized_query.startswith("good night"):
                greeting = "Good night! Wishing you a restful evening."
            elif normalized_query.startswith("good "):
                greeting = f"{normalized_query.capitalize()}! How can I help you today?"
            elif normalized_query.startswith("happy ") or normalized_query.startswith("wish"):
                greeting = "Thank you! Wishing you the same. How can I help you today?"
            elif normalized_query.startswith("have a "):
                greeting = "Thank you! I hope you have a lovely day too."
            elif "how are you" in normalized_query:
                greeting = "I'm doing well, thank you! How can I help you today?"
            else:
                greeting = (
                    "Hello! I'm MY BOT ASSISTANT. You can ask me about workplace "
                    "policies, IT access, reimbursements, orders, or product support."
                )

            return {
                "response": greeting,
                "category": "greeting",
                "matched": True,
                "sources": [],
                "mode": "greeting",
            }

        # STEP 1: Retrieve relevant documents
        results, best_score = self.retrieve(
            user_query,
            top_k=top_k
        )

        # STEP 2: Handle questions not found in the knowledge base
        if not results:
            return {
                "response": (
                    "I'm sorry, I couldn't find relevant information "
                    "in my knowledge base. Please contact our support "
                    "team for further assistance."
                ),
                "category": "unknown",
                "confidence": round(best_score, 3),
                "matched": False,
                "sources": [],
                "mode": "retrieval_fallback"
            }

        # STEP 3: Prepare context from retrieved documents
        context_parts = []

        for index, result in enumerate(results, start=1):
            context_parts.append(
                f"""
                Source {index}
                Category: {result['category']}
                Title: {result['question']}
                Information: {result['answer']}
                """
            )

        context = "\n".join(context_parts)

        # STEP 4: Create the instruction prompt for Gemini
        prompt = f"""
        You are MY BOT ASSISTANT, a helpful and professional support
        assistant.

        Answer the user's question using ONLY the information
        provided in the knowledge base context below.

        Instructions:
        1. Give clear, natural and conversational answers.
        2. Do not invent policies, prices, dates or facts.
        3. If the context does not contain enough information,
        clearly say that you do not have that information.
        4. Combine relevant information when necessary.
        5. Avoid repeating the same information.
        6. Do not mention internal retrieval scores or embeddings.
        7. Keep the answer concise but useful.

        KNOWLEDGE BASE CONTEXT:
        {context}

        USER QUESTION:
        {user_query}

        MY BOT ASSISTANT ANSWER:
        """

        # STEP 5: Generate the answer using Gemini
        try:
            gemini_response = self.gemini_client.models.generate_content(
                model=self.gemini_model,
                contents=prompt,
                config={
                    "temperature": 0.3,
                    "max_output_tokens": 600
                }
            )

            generated_answer = (gemini_response.text or "").strip()

            if not generated_answer:
                raise ValueError("Gemini returned an empty response.")

        except Exception as error:
            print("Gemini generation error:", error)

            # Safe fallback to the retrieved answer
            generated_answer = (
                results[0]["answer"]
            )

            generation_mode = "retrieval_fallback"

        else:
            generation_mode = "generative_rag"

        # STEP 6: Prepare source citations
        sources = []

        for result in results:
            source = result.get("source") or {}

            sources.append({
                "title": source.get("title", result["question"]),
                "url": source.get("url", ""),
                "excerpt": source.get("excerpt", result["answer"][:180]),
                "category": result["category"],
                "similarity": round(result["score"], 3)
            })

        # STEP 7: Return the final response
        return {
            "response": generated_answer,
            "category": results[0]["category"],
            "confidence": round(best_score, 3),
            "matched": True,
            "sources": sources,
            "mode": generation_mode
        }
 

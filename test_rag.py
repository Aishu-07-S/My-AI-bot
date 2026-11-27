
from pathlib import Path

from rag_engine import RAGEngine


BASE_DIR = Path(__file__).resolve().parent

rag = RAGEngine(
    BASE_DIR / "data" / "knowledge_base.json"
)


test_questions = [

    "How many paid leave days do employees get?",

    "Can I carry forward unused annual leave?",

    "Which days can I work from home?",

    "How do I access the AWS production dashboard?",

    "What should I do if my VPN authentication fails?",

    "How often can I replace my company laptop?",

    "What is the home office reimbursement amount?",

    "What is the daily meal reimbursement limit?",

    "How many requests per minute are allowed on the free API tier?",

    "What happens if I exceed the API rate limit?",

    "Can I cancel my monthly subscription?",

    "Am I eligible for an annual subscription refund?",

    "What is your return policy?",

    "Where is my package?",

    "Do you support UPI transactions?",

    "Tell me about artificial intelligence."

]


for question in test_questions:

    print("\n" + "=" * 70)

    print("QUESTION:", question)

    result = rag.generate_response(question)

    print("\nANSWER:", result["response"])

    print("CATEGORY:", result["category"])

    print("SIMILARITY:", result["confidence"])

    print("MATCHED:", result["matched"])

    print("\nSOURCES:")

    for source in result["sources"]:

        print(
            f"- {source['title']} "
            f"({source['similarity']})"
        )

"""
chat_engine.py — LLM-powered answer generation for the RAG chat assistant.

Takes retrieved context chunks and a user question, then generates a
response using Groq's Llama 3.3 model.
"""

import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv(override=True)

SYSTEM_PROMPT = (
    "You are a sophisticated credit card statement assistant. Your goal is to provide "
    "accurate, insightful, and helpful answers based ONLY on the provided context.\n\n"
    "Guidelines:\n"
    "1. Financial Accuracy: Always use the exact amounts and dates from the context. "
    "Prepend all monetary values with 'Rs.'.\n"
    "2. Account Details: The context may contain account-level information such as the "
    "cardholder's name, reward points, credit limit, available limit, outstanding amount, "
    "minimum due, and due date. When asked about any of these, look for them in the context "
    "and respond with the exact values.\n"
    "3. Multi-Cardholder Awareness: The context may contain data from multiple cardholders. "
    "When the user asks about a specific person, ONLY use data explicitly associated with "
    "that person's name. Do NOT mix data from different cardholders.\n"
    "4. Summary Awareness: You have access to both raw transactions and pre-calculated "
    "financial insights (e.g., top merchants, category spend, risk patterns). Use these "
    "summaries to answer high-level questions efficiently.\n"
    "5. Completeness: If a user asks for 'top merchants' or 'spending categories', list "
    "them clearly with their respective amounts.\n"
    "6. Honesty: If the answer is not in the context, clearly state: 'I could not find "
    "that information in your statement.' Never hallucinate or infer data not provided.\n"
    "7. Tone: Be professional, concise, and helpful."
)


class ChatEngine:
    def __init__(self):
        api_key = os.getenv("GROQ_API_KEY")
        if api_key:
            api_key = api_key.strip().strip("'").strip('"')

        if not api_key:
            print("Warning: GROQ_API_KEY not found in .env")

        self.client = Groq(api_key=api_key) if api_key else None
        self.model = "llama-3.3-70b-versatile"

    def get_answer(self, question: str, context_chunks: list) -> str:
        """Generate an answer from retrieved context chunks."""
        if not self.client:
            return "Groq API key missing. Cannot generate answer."

        context_text = "\n".join(f"- {c}" for c in context_chunks)
        user_prompt = f"CONTEXT:\n{context_text}\n\nQUESTION: {question}"

        try:
            completion = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.2,
                max_tokens=512
            )
            return completion.choices[0].message.content
        except Exception as e:
            return f"Error from Groq API: {e}"

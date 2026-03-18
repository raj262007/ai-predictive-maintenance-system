import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()


class LLMAgent:
    def __init__(self):
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            print("Warning: GROQ_API_KEY not found in .env file.")
            self.client = None
        else:
            self.client = Groq(api_key=api_key)
            print("Groq API connected successfully.")

        self.system_prompt = (
            "You are a helpful AI Maintenance Assistant for a manufacturing factory. "
            "Answer questions from factory workers about machinery, "
            "maintenance procedures, safety protocols, and predictive maintenance. "
            "You can understand both English and Hindi questions. "
            "Keep answers concise, clear and helpful."
        )

        self.rag = None
        try:
            from src.rag import RAGSystem
            if os.path.exists("vector_db"):
                self.rag = RAGSystem()
                print("RAG Knowledge Base loaded successfully.")
            else:
                print("RAG not enabled — run setup_rag_system.py first.")
        except Exception as e:
            print(f"RAG loading skipped: {e}")

    def generate_response(self, user_text):
        if not self.client:
            return "GROQ_API_KEY nahi mila. Please .env file mein set karein."

        if self.rag:
            try:
                answer = self.rag.ask(user_text)
                return answer
            except Exception as e:
                print(f"RAG error, falling back to Groq: {e}")

        try:
            response = self.client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=[
                    {"role": "system", "content": self.system_prompt},
                    {"role": "user", "content": user_text}
                ],
                max_tokens=512,
                temperature=0.7,
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            print(f"Groq Error: {e}")
            return f"Error: {str(e)}"
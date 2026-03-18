# src/rag.py
# ─────────────────────────────────────────────
# RAG (Retrieval-Augmented Generation) System
# ─────────────────────────────────────────────

import os
import sqlite3
from dotenv import load_dotenv

from langchain_google_genai import GoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from langchain_chroma import Chroma
from langchain.chains import RetrievalQA
from langchain_core.prompts import PromptTemplate

load_dotenv()

DB_PATH = "data/maintenance.db"


class RAGSystem:
    """
    Retrieval-Augmented Generation System
    - Uses ChromaDB as vector store
    - Uses Gemini for embeddings + LLM responses
    - Syncs from maintenance.db on startup
    """

    def __init__(self, db_path: str = "vector_db"):
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY not found in .env file. Please add it.")

        # ── Embeddings (Gemini) ────────────────────────────────────────
        self.embeddings = GoogleGenerativeAIEmbeddings(
            model="models/embedding-001",
            google_api_key=api_key
        )

        # ── ChromaDB vector store ──────────────────────────────────────
        self.db_path = db_path
        self.vectorstore = Chroma(
            persist_directory=db_path,
            embedding_function=self.embeddings
        )

        # ── LLM (Gemini) ───────────────────────────────────────────────
        self.llm = GoogleGenerativeAI(
            model="gemini-1.5-flash",
            google_api_key=api_key,
            temperature=0.3
        )

        # ── Prompt Template ────────────────────────────────────────────
        prompt_template = """You are an expert AI Maintenance Assistant for a manufacturing factory.
Use the following context from maintenance logs and documents to answer the question.
If the context does not contain the answer, say "I don't have that information in my knowledge base."
Keep your answer concise and helpful.

Context:
{context}

Question: {question}

Answer:"""

        prompt = PromptTemplate(
            input_variables=["context", "question"],
            template=prompt_template
        )

        # ── RetrievalQA Chain ──────────────────────────────────────────
        self.chain = RetrievalQA.from_chain_type(
            llm=self.llm,
            chain_type="stuff",
            retriever=self.vectorstore.as_retriever(
                search_kwargs={"k": 3}
            ),
            chain_type_kwargs={"prompt": prompt},
            return_source_documents=False
        )

    def sync_from_database(self):
        """Sync maintenance logs from SQLite DB into ChromaDB vector store."""
        try:
            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()
            cursor.execute("SELECT record_id, machine_id, operating_status, failure_description FROM maintenance_records LIMIT 200")
            rows = cursor.fetchall()
            conn.close()

            if not rows:
                print("No records found in database to sync.")
                return

            docs = []
            ids = []
            for row in rows:
                record_id, machine_id, status, failure_desc = row
                text = f"Machine {machine_id} status: {status}. {failure_desc or 'No failure description.'}"
                docs.append(text)
                ids.append(str(record_id))

            self.vectorstore.add_texts(texts=docs, ids=ids)
            print(f"RAG Synced — {len(docs)} records added to vector store.")

        except Exception as e:
            print(f"Sync error: {e}")

    def search(self, query: str, top_k: int = 3):
        """Search the vector store for relevant documents."""
        try:
            results = self.vectorstore.similarity_search(query, k=top_k)
            return [doc.page_content for doc in results]
        except Exception as e:
            print(f"Search error: {e}")
            return []

    def ask(self, question: str) -> str:
        """Ask a question and get an answer based on maintenance logs."""
        try:
            result = self.chain.invoke({"query": question})
            return result.get("result", "I could not generate a response.")
        except Exception as e:
            print(f"RAG Error: {e}")
            return "I'm having trouble accessing the knowledge base right now."


if __name__ == "__main__":
    rag = RAGSystem()
    rag.sync_from_database()
    while True:
        q = input("\nAsk a question (or 'exit'): ")
        if q.lower() == "exit":
            break
        print("Answer:", rag.ask(q))

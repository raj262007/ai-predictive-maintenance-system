from src.rag import RAGSystem
from src.llm_agent import LLMAgent

# Initialize
rag = RAGSystem()
llm = LLMAgent()

# 🔥 AUTO SYNC (OPTION 1)
rag.sync_from_database()

print("System Ready 🚀")

while True:

    user_input = input("Ask: ")

    if user_input == "exit":
        break

    # 🔍 RAG Search
    retrieved_logs = rag.search(user_input)

    context = f"""
    Relevant Maintenance Logs:
    {retrieved_logs}
    """

    # 🧠 LLM Response
    response = llm.generate_response(user_input, context)

    print("AI:", response)
# setup_rag_system.py
# ─────────────────────────────────────────────
# Index documents into ChromaDB vector database
# ─────────────────────────────────────────────
# Run this once to build the knowledge base.
# After running, it creates a 'vector_db/' folder.
#
# Supported sources:
#   - PDF files in docs/
#   - maintenance.db (machine records from SQLite)
#   - data/processed_data.csv (sensor data)

import os
import sqlite3
import pandas as pd
from dotenv import load_dotenv

from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_chroma import Chroma
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain.schema import Document

load_dotenv()

DB_PATH = "vector_db"

# ── 1. Load API key ─────────────────────────────────────────────────────────────
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise ValueError("Please set GEMINI_API_KEY in your .env file.")

print("=" * 55)
print("  🔨 RAG System Setup — Building Knowledge Base")
print("=" * 55)

documents = []

# ── 2. Load PDF files from docs/ folder ─────────────────────────────────────────
pdf_dir = "docs"
if os.path.exists(pdf_dir):
    try:
        from langchain_community.document_loaders import PyPDFLoader
        for fname in os.listdir(pdf_dir):
            if fname.lower().endswith(".pdf"):
                path = os.path.join(pdf_dir, fname)
                print(f"📄 Loading PDF: {fname}")
                loader = PyPDFLoader(path)
                documents.extend(loader.load())
    except Exception as e:
        print(f"⚠️  PDF loading error: {e}")
else:
    print(f"ℹ️  No 'docs/' folder found — skipping PDF loading.")
    print(f"   Tip: Create 'docs/' and add maintenance manuals (PDF) for rich context.")

# ── 3. Load from SQLite maintenance.db ─────────────────────────────────────────
try:
    conn = sqlite3.connect("data/maintenance.db")
    df = pd.read_sql_query("SELECT * FROM maintenance_records LIMIT 200", conn)
    conn.close()

    for _, row in df.iterrows():
        text = (
            f"Machine {row.get('machine_id','?')} in Factory {row.get('factory_id','?')} "
            f"at {row.get('timestamp','?')}: Status={row.get('operating_status','?')}, "
            f"Temperature={row.get('temperature_celsius','?')}°C, "
            f"Vibration={row.get('vibration_level','?')}, "
            f"Pressure={row.get('pressure_psi','?')} PSI, "
            f"Runtime={row.get('runtime_hours','?')} hrs, "
            f"Downtime={row.get('downtime_minutes','?')} min."
        )
        documents.append(Document(
            page_content=text,
            metadata={"source": "maintenance_db", "machine_id": str(row.get("machine_id", ""))}
        ))

    print(f"✅ Loaded {len(df)} maintenance records from database.")
except Exception as e:
    print(f"⚠️  Could not load database records: {e}")

# ── 4. Add general maintenance knowledge as text ────────────────────────────────
general_knowledge = [
    "If temperature exceeds 95°C, the machine is critically overheating. Immediately check the cooling system, fans, and coolant level.",
    "Vibration levels above 1.5 mm/s are dangerous. This often indicates bearing wear, shaft misalignment, or loose fasteners.",
    "Pressure readings above 150 PSI are critical. Inspect pressure relief valves, seals, and fluid lines immediately.",
    "Machines with downtime exceeding 500 minutes in a shift should be flagged for priority inspection to identify recurring faults.",
    "Scheduled maintenance intervals should be followed every 500 runtime hours to prevent unexpected failures.",
    "Operating status 'error' means the machine recorded a sensor anomaly. Combine with temperature, vibration, and pressure data to diagnose.",
    "Random Forest model is used to predict machine failure probability based on: temperature, vibration, pressure, runtime hours, and downtime minutes.",
    "Factory managers can say 'previous report' to get the last database record for a machine, or 'current report' to run a live AI diagnosis.",
    "To run the system: python main_voice.py. The assistant will listen for voice commands.",
    "The SQLite database 'data/maintenance.db' contains all historical machine records and can be queried for past failures.",
]

for text in general_knowledge:
    documents.append(Document(
        page_content=text,
        metadata={"source": "general_knowledge"}
    ))

print(f"✅ Added {len(general_knowledge)} general knowledge items.")

# ── 5. Split documents into chunks ──────────────────────────────────────────────
print("\n✂️  Splitting documents into chunks...")
splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
chunks = splitter.split_documents(documents)
print(f"✅ Total chunks: {len(chunks)}")

# ── 6. Create embeddings and store in ChromaDB ─────────────────────────────────
print("\n🧠 Creating embeddings with Google Gemini...")
embeddings = GoogleGenerativeAIEmbeddings(
    model="models/embedding-001",
    google_api_key=api_key
)

if os.path.exists(DB_PATH):
    import shutil
    shutil.rmtree(DB_PATH)
    print("🗑️  Cleared old vector database.")

vectorstore = Chroma.from_documents(
    documents=chunks,
    embedding=embeddings,
    persist_directory=DB_PATH
)

print(f"\n🎉 RAG Knowledge Base built successfully!")
print(f"   📂 Saved to: {DB_PATH}/")
print(f"   📊 Total documents indexed: {len(chunks)}")
print(f"\n💡 Now run: python main_voice.py")
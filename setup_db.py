import sqlite3
import os

print("🚀 Starting DB setup...")

db_file = "data/maintenance.db"
sql_file = "data/manufacturing_sqlite.sql"

# Delete old DB for clean start
if os.path.exists(db_file):
    os.remove(db_file)
    print(f"🗑️  Deleted existing database: {db_file}")

# Create new DB
conn = sqlite3.connect(db_file)
cursor = conn.cursor()
print(f"✅ Created new database: {db_file}")

# Read the SQLite-compatible SQL file
try:
    with open(sql_file, "r", encoding="utf-8") as f:
        sql_script = f.read()
    print("📄 SQL file loaded successfully")
except Exception as e:
    print("❌ Error reading SQL file:", e)
    conn.close()
    exit()

# Execute statement by statement
print("⚙️  Executing SQL script...")
errors = 0

statements = [s.strip() for s in sql_script.split(';') if s.strip()]
for stmt in statements:
    try:
        cursor.execute(stmt)
    except Exception as e:
        print(f"  ⚠️  Skipped: {e}")
        errors += 1

conn.commit()
conn.close()
print(f"✅ SQL execution completed ({errors} skipped)")

# Verify
print("\n🔍 Verifying database...")
conn = sqlite3.connect(db_file)
cursor = conn.cursor()

cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
tables = cursor.fetchall()
print("📊 Tables:", [t[0] for t in tables])

for table in tables:
    cursor.execute(f"SELECT COUNT(*) FROM {table[0]};")
    count = cursor.fetchone()[0]
    print(f"   • {table[0]}: {count} rows")

conn.close()
print("\n🎉 Database setup COMPLETE!")
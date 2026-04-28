import pandas as pd
import sqlite3
from datetime import datetime
from openai import OpenAI

# ---------- CONFIG ----------
DB_NAME = "sales.db"
CSV_FILE = "data.csv"
REPORT_FILE = "report.csv"

# ---------- OLLAMA CLIENT ----------
client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="EMPTY"
)

# ---------- CREATE DATABASE ----------
def create_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS sales (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        amount REAL,
        created_at TEXT
    )
    """)

    conn.commit()
    conn.close()

# ---------- INGEST CSV ----------
def ingest_data():
    print("📥 Ingesting data...")

    df = pd.read_csv(CSV_FILE)
    df.columns = ['name', 'amount']

    # clean data
    df = df[df['amount'] > 0]

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    # clear old data (avoid duplicates)
    cursor.execute("DELETE FROM sales")

    data = [
        (row['name'], row['amount'],
         datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        for _, row in df.iterrows()
    ]

    cursor.executemany("""
        INSERT INTO sales(name, amount, created_at)
        VALUES (?, ?, ?)
    """, data)

    conn.commit()
    conn.close()

# ---------- GENERATE REPORT ----------
def generate_report():
    print("📊 Generating report...")

    conn = sqlite3.connect(DB_NAME)

    query = """
    SELECT name, SUM(amount) as total
    FROM sales
    GROUP BY name
    ORDER BY total DESC
    """

    df = pd.read_sql(query, conn)
    df.to_csv(REPORT_FILE, index=False)

    conn.close()

    print("✅ Report saved to report.csv")

# ---------- ASK OLLAMA ----------
def ask_llm(question):
    print("🤖 Asking Ollama...")

    df = pd.read_csv(REPORT_FILE)
    data_text = df.to_string(index=False)

    prompt = f"""
You are a data analyst.
Answer ONLY using the data provided.

Data:
{data_text}

Question:
{question}
"""

    response = client.chat.completions.create(
        model="phi3:mini",
        messages=[{"role": "user", "content": prompt}]
    )

    print("\n💡 Answer:")
    print(response.choices[0].message.content)

# ---------- MAIN PIPELINE ----------
def run_pipeline():
    create_db()
    ingest_data()
    generate_report()
    ask_llm("Who has the highest sales?")

# ---------- RUN ----------
if __name__ == "__main__":
    run_pipeline()
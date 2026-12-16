
import sqlite3
import os
import json
import uuid
from datetime import datetime

from langchain_core.documents import Document
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_chroma import Chroma

from journal_analysis import JournalAnalysis


# Define database and vector storage paths
DB_PATH = "data/journal.db"
CHROMA_PATH = "data/chroma_db"

# Initialize storage variables
vector_store = None


# Create SQLite table and initialize Chroma
def initialize_storage() -> None:

    global vector_store

    # Create data directory if it does not exist
    os.makedirs("data", exist_ok=True)

    # Create SQLite database and table
    conn = sqlite3.connect(DB_PATH)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS journal_entries (
            id TEXT PRIMARY KEY,
            text TEXT,
            mood_score INTEGER,
            emotions TEXT,
            summary TEXT,
            date TEXT
        )
    """)

    conn.commit()
    conn.close()

    # Initialize HuggingFace embedding model
    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )

    # Initialize Chroma vector database
    vector_store = Chroma(
        collection_name="journal_entries",
        embedding_function=embeddings,
        persist_directory=CHROMA_PATH
    )


# Save journal entry in SQLite and Chroma
def save_entry(text: str, analysis: JournalAnalysis) -> str:

    # Generate unique entry ID
    entry_id = str(uuid.uuid4())

    # Get current date
    entry_date = datetime.now().strftime("%Y-%m-%d")

    # Connect to SQLite database
    conn = sqlite3.connect(DB_PATH)

    # Save original journal entry and analysis
    conn.execute("""
        INSERT INTO journal_entries
        (id, text, mood_score, emotions, summary, date)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        entry_id,
        text,
        analysis["mood_score"],
        json.dumps(analysis["emotions"]),
        analysis["summary"],
        entry_date
    ))

    conn.commit()
    conn.close()

    # Store journal text in Chroma for semantic search
    vector_store.add_documents(
        documents=[
            Document(
                page_content=text,
                metadata={
                    "entry_id": entry_id,
                    "date": entry_date,
                    "mood_score": analysis["mood_score"]
                }
            )
        ],
        ids=[entry_id]
    )

    return entry_id


# Retrieve journal entries between two dates
def get_entries_by_date(
    start_date: str,
    end_date: str
) -> list[dict]:

    conn = sqlite3.connect(DB_PATH)

    # Fetch entries within the given date range
    cursor = conn.execute("""
        SELECT * FROM journal_entries
        WHERE date BETWEEN ? AND ?
        ORDER BY date DESC
    """, (start_date, end_date))

    rows = cursor.fetchall()

    # Convert database rows into dictionaries
    columns = [column[0] for column in cursor.description]

    entries = []

    for row in rows:
        entry = dict(zip(columns, row))

        # Convert stored JSON emotions back into a list
        entry["emotions"] = json.loads(entry["emotions"])

        entries.append(entry)

    conn.close()

    return entries


# Calculate average mood score using SQLite data
def get_mood_average(
    start_date: str,
    end_date: str
) -> float:

    conn = sqlite3.connect(DB_PATH)

    # Calculate average mood score
    cursor = conn.execute("""
        SELECT AVG(mood_score)
        FROM journal_entries
        WHERE date BETWEEN ? AND ?
    """, (start_date, end_date))

    result = cursor.fetchone()[0]

    conn.close()

    # Return zero if no entries exist
    return float(result) if result is not None else 0.0


# Search journal entries based on meaning
def search_journal(
    query: str,
    k: int = 4
) -> list[Document]:

    # Find similar journal entries using Chroma
    results = vector_store.similarity_search(
        query,
        k=k
    )

    return results

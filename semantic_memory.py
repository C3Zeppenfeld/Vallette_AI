import json
import math
import sqlite3
import urllib.request
from pathlib import Path

# ==========================================
# VALLETTE v0.4 - SEMANTIC MEMORY ENGINE
# TEMPLAR SECURITY
# ==========================================

BASE_DIR = Path(__file__).resolve().parent
DATABASE = BASE_DIR / "vallette_memory.db"

OLLAMA_URL = "http://localhost:11434/api/embed"
EMBEDDING_MODEL = "nomic-embed-text"


# ==========================================
# GENERATE TEXT EMBEDDINGS
# ==========================================

def generate_embedding(text):

    payload = {
        "model": EMBEDDING_MODEL,
        "input": text
    }

    request = urllib.request.Request(
        OLLAMA_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    with urllib.request.urlopen(request, timeout=120) as response:
        result = json.loads(response.read().decode("utf-8"))

    return result["embeddings"][0]


# ==========================================
# INITIALIZE EMBEDDING STORAGE
# ==========================================

def initialize_semantic_memory():

    with sqlite3.connect(DATABASE) as connection:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS memory_embeddings (
                memory_id INTEGER PRIMARY KEY,
                embedding TEXT NOT NULL
            )
        """)


# ==========================================
# SAVE EMBEDDING FOR A MEMORY
# ==========================================

def store_embedding(memory_id, text):

    embedding = generate_embedding(text)

    with sqlite3.connect(DATABASE) as connection:

        connection.execute(
            """
            INSERT OR REPLACE INTO memory_embeddings
            (memory_id, embedding)
            VALUES (?, ?)
            """,
            (memory_id, json.dumps(embedding))
        )


# ==========================================
# CALCULATE COSINE SIMILARITY
# ==========================================

def cosine_similarity(vector_a, vector_b):

    dot_product = sum(
        a * b for a, b in zip(vector_a, vector_b)
    )

    magnitude_a = math.sqrt(
        sum(a * a for a in vector_a)
    )

    magnitude_b = math.sqrt(
        sum(b * b for b in vector_b)
    )

    if magnitude_a == 0 or magnitude_b == 0:
        return 0

    return dot_product / (magnitude_a * magnitude_b)


# ==========================================
# SEARCH MEMORIES SEMANTICALLY
# ==========================================

def semantic_recall(query, limit=5):

    query_embedding = generate_embedding(query)

    with sqlite3.connect(DATABASE) as connection:

        cursor = connection.execute("""
            SELECT m.id, m.category, m.content, e.embedding
            FROM memories m
            JOIN memory_embeddings e
            ON m.id = e.memory_id
        """)

        rows = cursor.fetchall()

    results = []

    for memory_id, category, content, embedding_json in rows:

        memory_embedding = json.loads(embedding_json)

        score = cosine_similarity(
            query_embedding,
            memory_embedding
        )

        results.append(
            (score, memory_id, category, content)
        )

    results.sort(reverse=True)

    return results[:limit]


# ==========================================
# INDEX EXISTING LONG-TERM MEMORIES
# ==========================================

def index_existing_memories():

    initialize_semantic_memory()

    with sqlite3.connect(DATABASE) as connection:
        rows = connection.execute("""
            SELECT m.id, m.content
            FROM memories m
            LEFT JOIN memory_embeddings e
                ON m.id = e.memory_id
            WHERE e.memory_id IS NULL
            ORDER BY m.id
        """).fetchall()

    indexed_count = 0

    for memory_id, content in rows:

        store_embedding(memory_id, content)
        indexed_count += 1

        print(f"Indexed memory #{memory_id}")

    return indexed_count


# ==========================================
# DELETE A MEMORY EMBEDDING
# ==========================================

def delete_embedding(memory_id):

    with sqlite3.connect(DATABASE) as connection:

        connection.execute(
            """
            DELETE FROM memory_embeddings
            WHERE memory_id = ?
            """,
            (memory_id,)
        )


# ==========================================
# REFRESH AN EXISTING MEMORY EMBEDDING
# ==========================================

def refresh_embedding(memory_id, new_content):

    # Generate a new embedding from updated text
    store_embedding(memory_id, new_content)

    return True
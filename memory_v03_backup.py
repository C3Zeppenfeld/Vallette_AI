import sqlite3
from pathlib import Path
from datetime import datetime

# ==========================================
# VALLETTE v0.3 - LONG-TERM MEMORY MODULE
# TEMPLAR SECURITY
# ==========================================

BASE_DIR = Path(__file__).resolve().parent
DATABASE = BASE_DIR / "vallette_memory.db"


# ==========================================
# INITIALIZE LONG-TERM MEMORY
# ==========================================

def initialize_long_term_memory():

    with sqlite3.connect(DATABASE) as connection:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS memories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category TEXT NOT NULL,
                content TEXT NOT NULL,
                importance INTEGER DEFAULT 1,
                created_at TEXT NOT NULL
            )
        """)


# ==========================================
# SAVE IMPORTANT MEMORY
# ==========================================

def remember(category, content, importance=1):

    timestamp = datetime.now().isoformat()

    with sqlite3.connect(DATABASE) as connection:

        connection.execute(
            """
            INSERT INTO memories
            (category, content, importance, created_at)
            VALUES (?, ?, ?, ?)
            """,
            (category, content, importance, timestamp)
        )


# ==========================================
# SEARCH LONG-TERM MEMORY
# ==========================================

def recall(keyword):

    with sqlite3.connect(DATABASE) as connection:

        cursor = connection.execute(
            """
            SELECT category, content
            FROM memories
            WHERE content LIKE ?
            ORDER BY importance DESC
            LIMIT 10
            """,
            (f"%{keyword}%",)
        )

        return cursor.fetchall()


# ==========================================
# VIEW ALL MEMORIES
# ==========================================

def list_memories():

    with sqlite3.connect(DATABASE) as connection:

        cursor = connection.execute(
            """
            SELECT id, category, content, importance
            FROM memories
            ORDER BY importance DESC
            """
        )

        return cursor.fetchall()


# ==========================================
# DELETE MEMORY
# ==========================================

def forget(memory_id):

    with sqlite3.connect(DATABASE) as connection:

        connection.execute(
            """
            DELETE FROM memories
            WHERE id = ?
            """,
            (memory_id,)
        )
# ==========================================
# UPDATE EXISTING LONG-TERM MEMORY
# ==========================================

def update_memory(memory_id, new_content):

    # Prevent empty memories
    if not new_content.strip():
        return False

    with sqlite3.connect(DATABASE) as connection:

        cursor = connection.execute(
            """
            UPDATE memories
            SET content = ?
            WHERE id = ?
            """,
            (new_content.strip(), memory_id)
        )

        return cursor.rowcount > 0
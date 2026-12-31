import json
import sqlite3
import urllib.request
from pathlib import Path
from datetime import datetime

# ==========================================
# VALLETTE v0.2 - PERSISTENT MEMORY
# TEMPLAR SECURITY
# ==========================================

MODEL = "vallette"
OLLAMA_URL = "http://localhost:11434/api/chat"

# Store memory in the same folder as this script
BASE_DIR = Path(__file__).resolve().parent
DATABASE = BASE_DIR / "vallette_memory.db"

# Number of previous messages to remember
MEMORY_LIMIT = 100


# ==========================================
# CREATE MEMORY DATABASE
# ==========================================

def initialize_memory():
    with sqlite3.connect(DATABASE) as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL
            )
        """)


# ==========================================
# SAVE A MESSAGE
# ==========================================

def save_message(role, content):
    timestamp = datetime.now().isoformat()

    with sqlite3.connect(DATABASE) as connection:
        connection.execute(
            """
            INSERT INTO conversations
            (timestamp, role, content)
            VALUES (?, ?, ?)
            """,
            (timestamp, role, content)
        )


# ==========================================
# LOAD PREVIOUS MESSAGES
# ==========================================

def load_memory():
    with sqlite3.connect(DATABASE) as connection:
        cursor = connection.execute(
            """
            SELECT role, content
            FROM conversations
            ORDER BY id DESC
            LIMIT ?
            """,
            (MEMORY_LIMIT,)
        )

        rows = cursor.fetchall()

    # Reverse to restore chronological order
    rows.reverse()

    return [
        {"role": role, "content": content}
        for role, content in rows
    ]


# ==========================================
# COMMUNICATE WITH OLLAMA
# ==========================================

def ask_vallette(user_input):

    messages = load_memory()

    messages.append({
        "role": "user",
        "content": user_input
    })

    payload = {
        "model": MODEL,
        "messages": messages,
        "stream": False
    }

    request = urllib.request.Request(
        OLLAMA_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    with urllib.request.urlopen(
        request,
        timeout=180
    ) as response:

        result = json.loads(
            response.read().decode("utf-8")
        )

    reply = result["message"]["content"]

    # Save conversation after successful response
    save_message("user", user_input)
    save_message("assistant", reply)

    return reply


# ==========================================
# MAIN APPLICATION
# ==========================================

def main():

    initialize_memory()

    print("================================")
    print("       VALLETTE AI v0.2")
    print("       TEMPLAR SECURITY")
    print("       PERSISTENT MEMORY ACTIVE")
    print("================================")

    print("Type 'exit' to end the conversation.\n")

    while True:

        user_input = input("Carl: ").strip()

        if user_input.lower() == "exit":
            print("VALLETTE: Until next time, Carl.")
            break

        if not user_input:
            continue

        try:
            reply = ask_vallette(user_input)

            print(f"\nVALLETTE: {reply}\n")

        except Exception as error:
            print(f"\nError: {error}\n")


if __name__ == "__main__":
    main()

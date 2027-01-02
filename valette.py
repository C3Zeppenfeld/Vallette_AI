import json
import sqlite3
import urllib.request
from pathlib import Path
from datetime import datetime
from memory import initialize_long_term_memory, recall, remember, list_memories, forget, update_memory
from athena import ask_athena

# ==========================================
# VALETTE v0.2 - PERSISTENT MEMORY
# TEMPLAR SECURITY
# ==========================================

MODEL = "Valette"
CODING_MODEL = "qwen2.5-coder:3b"
OLLAMA_URL = "http://localhost:11434/api/chat"

# Store memory in the same folder as this script
BASE_DIR = Path(__file__).resolve().parent
DATABASE = BASE_DIR / "vallette_memory.db"

# Number of previous messages to remember
MEMORY_LIMIT = 100

# ==========================================
# AUTOMATIC MODEL SELECTION
# ==========================================

# ==========================================
# ATHENA RESEARCH DETECTION
# ==========================================

def is_research_question(user_input):
    research_keywords = [
        "research",
        "history",
        "historical",
        "archaeology",
        "anthropology",
        "data analysis",
        "analyze data",
        "statistics",
        "scientific",
        "academic",
        "sources",
        "citations",
        "investigate",
        "research paper"
    ]

    user_text = user_input.lower()

    return any(
        keyword in user_text
        for keyword in research_keywords
    )

def select_model(user_input):
    coding_keywords = [
        "python",
        "javascript",
        "html",
        "css",
        "powershell",
        "programming",
        "coding",
        "debug",
        "script",
        "function",
        "write code",
        "fix code"
    ]

    user_text = user_input.lower()

    for keyword in coding_keywords:
        if keyword in user_text:
            return CODING_MODEL

    return MODEL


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

def ask_valette(user_input):

    # Load recent conversation history
    messages = load_memory()

    # Search long-term memory using words from the question
    import re
    keywords = re.findall(r"\b\w+\b", user_input.lower())

    relevant_memories = []

    for keyword in keywords:
        if len(keyword) > 3:
            results = recall(keyword)
            relevant_memories.extend(results)

    # Remove duplicate memories
    relevant_memories = list(dict.fromkeys(relevant_memories))
    
    print("DEBUG - Retrieved memories:", relevant_memories)

    # Add relevant memories to the AI's context
    if relevant_memories:

        memory_text = "\n".join(
            f"- {category}: {content}"
            for category, content in relevant_memories[:10]
        )
        messages.insert(0, {
    "role": "system",
    "content": (
        "You are VALETTE, Carl's personal AI assistant "
        "developed for Templar Security.\n\n"

        "You have access to a persistent memory system "
        "managed by your Python application.\n"

        "The following information was retrieved from "
        "Carl's long-term memory database.\n\n"

        "IMPORTANT INSTRUCTIONS:\n"
        "1. Use relevant retrieved memories when answering.\n"
        "2. Do not claim you cannot remember information "
        "when relevant memory is provided.\n"
        "3. Answer questions about Carl using the "
        "information available in memory.\n"
        "4. Do not invent personal information.\n"
        "5. If information is unavailable, say so honestly.\n\n"

        "RETRIEVED MEMORIES:\n"
        + memory_text
    )
})

    messages.append({
        "role": "user",
        "content": user_input
    })

    payload = {
        "model": select_model(user_input),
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
    initialize_long_term_memory()

    print("================================")
    print("       VALETTE AI v0.2")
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
               
        # Delete a long-term memory with confirmation

        if user_input.lower().startswith("forget:"):

            memory_id_text = user_input.split(":", 1)[1].strip()

            if not memory_id_text.isdigit():
                print("\nVALETTE: Please provide a valid memory ID.\n")
                continue

            memory_id = int(memory_id_text)

            saved_memories = list_memories()

            matching_memory = next(
                (memory for memory in saved_memories
                 if memory[0] == memory_id),
                None
            )

            if matching_memory is None:
                print("\nVALETTE: Memory not found.\n")
                continue

            print(
                f"\nVALETTE: You are about to delete:\n"
                f"{matching_memory[2]}\n"
            )

            confirmation = input(
                "Type YES to confirm deletion: "
            )

            if confirmation == "YES":

                forget(memory_id)

                print("\nVALETTE: Memory deleted successfully.\n")

            else:
                print("\nVALETTE: Deletion canceled.\n")

            continue
        # Display all saved long-term memories
        if user_input.lower() == "memories":

            saved_memories = list_memories()

            if saved_memories:

                print("\n===== VALETTE LONG-TERM MEMORIES =====")

                for memory_id, category, content, importance in saved_memories:
                    print(
                        f"[{memory_id}] "
                        f"({category}) "
                        f"{content} "
                        f"[Importance: {importance}]"
                    )

                print("=====================================\n")

            else:
                print(
                    "\nVALETTE: No long-term memories saved yet.\n"
                )

            continue
        # Save long-term memories from conversation commands
        if user_input.lower().startswith("remember:"):

            memory_content = user_input.split(":", 1)[1].strip()

            if memory_content:

                remember(
                    category="personal",
                    content=memory_content,
                    importance=5
                )

                print(
                    "\nVALETTE: I have saved that to my long-term memory.\n"
                )

            else:
                print(
                    "\nVALETTE: Please tell me what you want me to remember.\n"
                )

            continue
        # Update an existing long-term memory
        if user_input.lower().startswith("update memory:"):

            memory_id_text = user_input.split(":", 1)[1].strip()

            if not memory_id_text.isdigit():
                print("\nVALETTE: Please provide a valid memory ID.\n")
                continue

            memory_id = int(memory_id_text)

            saved_memories = list_memories()

            matching_memory = next(
                (memory for memory in saved_memories
                 if memory[0] == memory_id),
                None
            )

            if matching_memory is None:
                print("\nVALETTE: Memory not found.\n")
                continue

            print(
                f"\nVALETTE: Current memory:\n"
                f"{matching_memory[2]}\n"
            )

            new_content = input(
                "Enter the corrected memory: "
            ).strip()

            if not new_content:
                print("\nVALETTE: Update canceled.\n")
                continue

            print(
                f"\nVALETTE: New memory:\n"
                f"{new_content}\n"
            )

            confirmation = input(
                "Type YES to confirm update: "
            )

            if confirmation == "YES":

                if update_memory(memory_id, new_content):
                    print("\nVALETTE: Memory updated successfully.\n")
                else:
                    print("\nVALETTE: Memory update failed.\n")

            else:
                print("\nVALETTE: Update canceled.\n")

            continue
        try:
            if is_research_question(user_input):
                print("\nVALETTE: Consulting ATHENA...\n")
                reply = ask_athena(user_input)
                print(f"\nATHENA: {reply}\n")
            else:
                reply = ask_valette(user_input)
                print(f"\nVALETTE: {reply}\n")

        except Exception as error:
            print(f"\nError: {error}\n")


if __name__ == "__main__":
    main()
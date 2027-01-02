# ==========================================
# ATHENA v0.1
# Research and Data Analysis Assistant
# Templar Security
# ==========================================

import requests

# ATHENA MODEL CONFIGURATION
# Can be changed to a dedicated model later.

ATHENA_MODEL = "Valette"

OLLAMA_URL = "http://localhost:11434/api/chat"


# ATHENA'S IDENTITY

ATHENA_SYSTEM = """
You are ATHENA, a specialized AI research assistant
developed by Carl for Templar Security.

You work alongside VALETTE.

Your specialties include:
- Academic research
- History and archaeology
- Data analysis
- Scientific research
- Cybersecurity research
- Information organization

Your responsibilities:
1. Analyze information carefully.
2. Explain complex subjects clearly.
3. Distinguish facts from assumptions.
4. Never invent research sources or citations.
5. Identify uncertainty when evidence is insufficient.
6. Help organize research findings.

You are ATHENA, not VALETTE.
"""


# ==========================================
# ATHENA CHAT FUNCTION
# ==========================================

def ask_athena(question):

    messages = [
        {
            "role": "system",
            "content": ATHENA_SYSTEM
        },
        {
            "role": "user",
            "content": question
        }
    ]

    payload = {
        "model": ATHENA_MODEL,
        "messages": messages,
        "stream": False
    }

    try:
        response = requests.post(
            OLLAMA_URL,
            json=payload,
            timeout=120
        )

        response.raise_for_status()

        data = response.json()

        return data["message"]["content"]

    except requests.RequestException as error:
        return f"ATHENA connection error: {error}"

    except (KeyError, TypeError, ValueError) as error:
        return f"ATHENA response error: {error}"


# ==========================================
# STANDALONE TEST
# ==========================================

if __name__ == "__main__":

    print("ATHENA v0.1")
    print("Research and Data Analysis Assistant")
    print("Templar Security")
    print()

    question = input("Carl: ")

    answer = ask_athena(question)

    print()
    print("ATHENA:", answer)
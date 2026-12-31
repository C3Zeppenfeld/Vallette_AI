import json
import urllib.request

# VALLETTE v0.2
# Personal AI Assistant for Templar Security

MODEL = "vallette"
OLLAMA_URL = "http://localhost:11434/api/chat"

conversation = []

print("================================")
print("       VALLETTE AI v0.2")
print("       TEMPLAR SECURITY")
print("================================")
print("Type 'exit' to end the conversation.\n")

while True:
    user_input = input("Carl: ").strip()

    if user_input.lower() == "exit":
        print("VALLETTE: Until next time, Carl.")
        break

    if not user_input:
        continue

    messages = conversation + [
        {"role": "user", "content": user_input}
    ]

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

    try:
        with urllib.request.urlopen(request, timeout=180) as response:
            result = json.loads(response.read().decode("utf-8"))

        reply = result["message"]["content"]

        print(f"\nVALLETTE: {reply}\n")

        conversation.append(
            {"role": "user", "content": user_input}
        )

        conversation.append(
            {"role": "assistant", "content": reply}
        )

    except Exception as error:
        print(f"\nConnection error: {error}\n")
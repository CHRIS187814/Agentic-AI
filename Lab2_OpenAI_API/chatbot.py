"""Lab 2: SchoolDesk Assistant using the OpenAI Chat Completions API.

Features: secure key loading, single-turn, multi-turn with memory, error handling.
Run:  export OPENAI_API_KEY=...   then   python chatbot.py
"""
import os
from openai import (OpenAI, AuthenticationError, RateLimitError,
                    APIConnectionError, APIStatusError)

MODEL = "gpt-4o-mini"
SYSTEM_PROMPT = (
    "You are SchoolDesk Assistant, a warm and professional school-office coordinator. "
    "Help with school procedures and drafting letters/circulars. Never invent school-specific "
    "facts; if unsure, advise confirming with the school office. Keep answers under 150 words."
)


def get_api_key():
    """Read the key from Colab Secrets, else from an environment variable (never hard-code it)."""
    try:
        from google.colab import userdata
        return userdata.get("OPENAI_API_KEY")
    except Exception:
        return os.getenv("OPENAI_API_KEY")


client = OpenAI(api_key=get_api_key())


def ask(messages):
    """Call the API with basic exception handling. Returns reply text or None on failure."""
    try:
        r = client.chat.completions.create(
            model=MODEL, messages=messages, temperature=0.3, max_tokens=400)
        return r.choices[0].message.content
    except AuthenticationError:
        print("[Error] Invalid or missing API key.")
    except RateLimitError:
        print("[Error] Rate limit or quota exceeded. Try again later.")
    except APIConnectionError:
        print("[Error] Network problem. Check your connection.")
    except APIStatusError as e:
        print(f"[Error] API returned status {e.status_code}.")
    except Exception as e:
        print(f"[Unexpected error] {e}")
    return None


def single_turn(question):
    """One independent question, no memory."""
    return ask([{"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": question}])


class Chat:
    """Multi-turn conversation with a sliding-window memory."""

    def __init__(self, max_turns=10):
        self.history, self.max_turns = [], max_turns

    def send(self, text):
        self.history.append({"role": "user", "content": text})
        window = self.history[-self.max_turns * 2:]          # keep last N exchanges
        reply = ask([{"role": "system", "content": SYSTEM_PROMPT}] + window)
        if reply is None:
            self.history.pop()                               # drop failed turn
        else:
            self.history.append({"role": "assistant", "content": reply})
        return reply

    def reset(self):
        self.history.clear()


if __name__ == "__main__":
    chat = Chat()
    print("SchoolDesk Assistant (type 'quit' to exit, 'reset' to clear memory)")
    while True:
        user = input("You: ").strip()
        if user.lower() == "quit":
            break
        if user.lower() == "reset":
            chat.reset(); print("Memory cleared."); continue
        if user:
            reply = chat.send(user)
            if reply:
                print("Bot:", reply)

import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai

# ==============================
# Load Environment
# ==============================

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("GEMINI_API_KEY not found in .env")

client = genai.Client(api_key=API_KEY)

MODEL_NAME = "gemini-2.5-flash"

# ==============================
# Generate Answer
# ==============================

def generate_answer(prompt: str) -> str:
    """
    Sends the prompt to Gemini and returns the response.
    """
    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt
    )

    text = response.text or ""

    # Best-effort logging of raw LLM output to help debugging
    try:
        logs_dir = Path("logs")
        logs_dir.mkdir(exist_ok=True)
        with open(logs_dir / "raw_llm_responses.log", "a", encoding="utf-8") as f:
            f.write("---\n")
            f.write("PROMPT: " + (prompt[:1000] if prompt else "") + "\n")
            f.write(text + "\n")
    except Exception:
        pass

    return text


# ==============================
# Test
# ==============================

if __name__ == "__main__":

    while True:

        prompt = input("\nEnter your prompt (type 'exit' to quit): ")

        if prompt.lower() == "exit":
            break

        try:
            answer = generate_answer(prompt)

            print("\n" + "=" * 80)
            print(answer)
            print("=" * 80)

        except Exception as e:
            print(f"\nError: {e}")
import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai

from tools.sql_tool import SQLTool

# ==============================
# Load Gemini
# ==============================

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

MODEL_NAME = "gemini-2.5-flash"

# ==============================
# SQL Generator
# ==============================

def generate_sql(question: str, temperature: float = 0.0) -> str:

    sql_tool = SQLTool()

    schema = sql_tool.run("DESCRIBE model_dataset;")

    schema_text = schema.to_string(index=False)

    sql_tool.close()


    # Few-shot examples to show exact format expected
    examples = """
Example 1 - Question:
How many rows are in model_dataset?
SQL:
SELECT COUNT(*) FROM model_dataset;

Example 2 - Question:
What is the average 'fico_score' for customers with default flag = 1?
SQL:
SELECT AVG(fico_score) FROM model_dataset WHERE default_flag = 1;
"""

    # Stronger prompt: explicitly forbid markdown/backticks and require raw SQL only.
    prompt = f"""
You are an expert DuckDB SQL developer.

Follow the examples exactly. Return a single SQL statement only.

Examples:
{examples}

Database Schema:

{schema_text}

Rules (mandatory):
1) Return ONLY the SQL statement — no surrounding backticks, no markdown, no explanation, no commentary.
2) If your answer requires no SQL, reply with the exact token: NO_SQL
3) Use only columns from the schema and query ONLY the `model_dataset` table.
4) Use valid DuckDB SQL syntax. End the statement with a semicolon.

Question:
{question}
"""

    # The `google.genai` client `models.generate_content` may not accept a
    # `temperature` keyword depending on the installed SDK version. Call
    # without `temperature` (it will be ignored) to maintain compatibility.
    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt,
    )

    text = response.text or ""

    # Persist raw model output for debugging
    try:
        logs_dir = Path("logs")
        logs_dir.mkdir(exist_ok=True)
        with open(logs_dir / "raw_sql_responses.log", "a", encoding="utf-8") as f:
            f.write("---\n")
            f.write("QUESTION: " + question + "\n")
            f.write(text + "\n")
    except Exception:
        # best-effort logging; do not fail generation on logging errors
        pass

    return text.strip()


# ==============================
# Test
# ==============================

if __name__ == "__main__":

    question = input("Enter question: ")

    sql = generate_sql(question)

    print("\nGenerated SQL:\n")
    print(sql)
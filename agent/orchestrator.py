from typing import List, Dict, Any
from pathlib import Path
import sys
import os
import re

# Ensure project root is on sys.path so top-level package imports work when
# running the script directly (python agent\orchestrator.py) or as a module.
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

try:
    from llm.sql_generator import generate_sql
    from llm.gemini_client import generate_answer
    from tools.sql_tool import SQLTool
    from vectorstore.retriever import retrieve
except Exception as e:
    # Re-raise with clearer context
    raise ImportError(
        "Failed to import project modules. Ensure you're running from the project root "
        "or that the project root is on PYTHONPATH. Original error: " + str(e)
    )


def orchestrate(question: str, n_chunks: int = 3) -> Dict[str, Any]:
    """
    High-level orchestration:
    1. Retrieve relevant knowledge chunks
    2. Ask Gemini to generate a SQL query for `model_dataset`
    3. Execute the SQL and collect results
    4. Ask Gemini to summarize results in natural language using chunks

    Returns a dictionary with the generated SQL, SQL results, retrieved chunks,
    and an explanation text.
    """

    # 1) Retrieve context
    chunks = retrieve(question, n_results=n_chunks)

    # Format retrieved chunks for prompt
    context_text = "\n\n".join([
        f"Source: {c['source']} | Chunk: {c['chunk']}\n{c['content']}"
        for c in chunks
    ])

    # 2) Generate SQL using existing helper
    # Try to get SQL from the LLM, with low temperature for determinism.
    max_attempts = 2
    sql = None
    last_error = None
    for attempt in range(1, max_attempts + 1):
        try:
            sql_candidate = generate_sql(question, temperature=0.0)

            if sql_candidate is None:
                raise RuntimeError("LLM returned empty response")

            if sql_candidate.strip().upper() == "NO_SQL":
                sql = "NO_SQL"
                break

            # Try sanitize; sanitize_sql defined below will raise on invalid
            sql = sql_candidate
            # we'll attempt to sanitize later; break to proceed
            break

        except Exception as e:
            last_error = e
            if attempt == max_attempts:
                raise RuntimeError(f"Failed to generate SQL after {max_attempts} attempts: {e}")
            # otherwise retry
            continue

    # Robust sanitizer: extract SQL from fenced blocks or grab the first SQL-like
    # statement. Validate that the cleaned text starts with a SQL verb.
    def sanitize_sql(text: str) -> str:
        if not text:
            return text

        s = text.strip()

        # 1) Try to extract fenced code blocks: ```sql ... ``` or ~~~sql ... ~~~
        m = re.search(r"```(?:sql\s*)?\n?(.*?)```", s, flags=re.I | re.S)
        if not m:
            m = re.search(r"~~~(?:sql\s*)?\n?(.*?)~~~", s, flags=re.I | re.S)

        if m:
            candidate = m.group(1).strip()
        else:
            # Remove common leading fence markers if present and strip ticks
            candidate = re.sub(r"^```\s*sql\s*", "", s, flags=re.I).strip()
            candidate = re.sub(r"^```\s*", "", candidate, flags=re.I).strip()
            candidate = candidate.strip('`~ \n')

        # Find the first SQL statement starting with a SQL verb
        verb_match = re.search(r"(?i)\b(select|with|insert|update|delete|create|drop|alter)\b", candidate)
        if verb_match:
            start = verb_match.start()
            # Take until the first semicolon after the start, if present
            semicolon_pos = candidate.find(";", start)
            if semicolon_pos != -1:
                sql_stmt = candidate[start:semicolon_pos + 1].strip()
            else:
                sql_stmt = candidate[start:].strip()
        else:
            sql_stmt = candidate.strip()

        # Remove leading 'sql' token if present
        sql_stmt = re.sub(r"(?i)^sql\b", "", sql_stmt).strip()
        sql_stmt = sql_stmt.strip('`~ \n')

        # Validate
        if not re.match(r"(?i)^(select|with|insert|update|delete|create|drop|alter)\b", sql_stmt):
            raise RuntimeError(
                "Sanitized SQL does not start with a valid SQL verb.\n"
                f"Raw model output:\n{text!r}\n\nSanitized candidate:\n{sql_stmt!r}\n"
                "Strengthen the model prompt or inspect the model output."
            )

        return sql_stmt

    # If model explicitly returned NO_SQL, skip SQL execution and ask Gemini directly.
    if sql is None:
        raise RuntimeError(f"No SQL generated. Last error: {last_error}")

    if sql.strip().upper() == "NO_SQL":
        sql_clean = None
    else:
        sql_clean = sanitize_sql(sql)

    # If sql_clean is not None, enforce allowed verbs (SELECT/WITH) and limit
    if sql_clean:
        # Only allow read-only SELECT / WITH queries
        if not re.match(r"(?i)^(select|with)\b", sql_clean.strip()):
            raise RuntimeError(
                "Only read-only SELECT/WITH queries are allowed. The model returned a non-SELECT query."
            )

        # Ensure statement ends with semicolon
        if not sql_clean.strip().endswith(";"):
            sql_clean = sql_clean.strip().rstrip(';') + ';'

        # Add LIMIT 1000 if not present
        if not re.search(r"(?i)\blimit\b", sql_clean):
            # Insert LIMIT before final semicolon
            sql_clean = sql_clean.rstrip(';') + ' LIMIT 1000;'

    # Debug: show original and cleaned SQL
    print("\n[DEBUG] Generated SQL (raw):\n", sql)
    print("\n[DEBUG] Generated SQL (cleaned):\n", sql_clean)

    # 3) Execute SQL (with safety checks)
    sql_tool = SQLTool()

    if sql_clean is None:
        # NO_SQL: skip SQL execution and ask LLM to answer using chunks only
        results_text = ""
        df = None
    else:
        # Pre-validate with EXPLAIN to catch parse/semantic errors early
        try:
            sql_tool.conn.execute(f"EXPLAIN {sql_clean}")
        except Exception as e:
            sql_tool.close()
            raise RuntimeError(f"SQL EXPLAIN failed: {e}\nRaw SQL: {sql}\nCleaned SQL: {sql_clean}")

        try:
            df = sql_tool.run(sql_clean)
        except Exception as e:
            sql_tool.close()
            raise RuntimeError(f"SQL execution failed: {e}")

        # Convert results to a compact text for LLM
        results_text = df.to_string(index=False)

    sql_tool.close()

    # 4) Ask Gemini to explain the results, using chunks as context
    if sql_clean is None:
        # No SQL path: ask Gemini to answer using only the retrieved chunks
        explanation_prompt = f"""
You are an expert data analyst.

Use the provided knowledge chunks to answer the user's question in plain language.

Knowledge Chunks:
{context_text}

Question:
{question}

Requirements:
- Provide a one-line summary answer (concise).
- Then provide 3 short bullet insights grounding the answer in the chunks above.
- Finally, list 1-2 suggested follow-up questions or actions.
- Cite the source filename(s) used in each insight when possible.
"""
    else:
        explanation_prompt = f"""
You are an expert data analyst.

The model generated the following SQL (executed with a limit):
{sql_clean}

SQL Results (first rows):
{results_text}

Knowledge Chunks:
{context_text}

Question:
{question}

Requirements:
- Provide a one-line plain-language summary answering the question.
- Give 3 short actionable insights that are directly supported by the SQL results.
- For each insight, cite which chunk source (filename) supports it.
- If results are empty or inconclusive, state that and suggest next steps.
"""

    explanation = generate_answer(explanation_prompt)

    return {
        "question": question,
        "sql": sql_clean,
        "sql_raw": sql,
        "results_df": df,
        "results_text": results_text,
        "chunks": chunks,
        "explanation": explanation,
    }


if __name__ == "__main__":
    # Quick environment checks
    print(f"Working directory: {os.getcwd()}")
    print(f"Project root (inserted to sys.path): {ROOT}")

    # Pre-check common issues before prompting
    env_key = os.getenv("GEMINI_API_KEY")
    if not env_key:
        print("Warning: GEMINI_API_KEY not set in environment. Gemini calls will fail.")

    db_path = Path("data/duckdb/credit_risk.db")
    if not db_path.exists():
        print(f"Warning: DuckDB file not found at {db_path}. SQL queries may fail.")

    q = input("Enter your question: ")

    try:
        out = orchestrate(q)

        print("\n=== Generated SQL ===\n")
        print(out["sql"])

        print("\n=== Results (text) ===\n")
        print(out["results_text"]) 

        print("\n=== Explanation ===\n")
        print(out["explanation"]) 

    except Exception as exc:
        print(f"Error: {exc}")

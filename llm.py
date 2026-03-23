import subprocess


SQL_PROMPT = """\
You are an expert PostgreSQL query writer. Your job is to generate a single, precise SQL query.

## Full Table Schema (DDL)
```sql
{ddl}
```

## Most Relevant Columns Retrieved for This Question
{columns_context}

## User Question
{question}

## Instructions
- Write a valid PostgreSQL query that directly answers the question
- Use only columns that exist in the schema above
- Add clear aliases for computed/aggregated columns
- Use appropriate WHERE, GROUP BY, ORDER BY, LIMIT clauses as needed
- Do NOT explain the query — return ONLY the raw SQL

## SQL
"""


def build_context(retrieved: list[dict]) -> str:
    lines = []
    for r in retrieved:
        m = r["metadata"]
        desc = m.get("description") or "no description"
        lines.append(f"- {m['table']}.{m['column']} ({m['type']}): {desc}  [relevance: {r['score']}]")
    return "\n".join(lines)


def generate_sql(question: str, retrieved: list[dict], ddl: str) -> str:
    prompt = SQL_PROMPT.format(
        ddl=ddl,
        columns_context=build_context(retrieved),
        question=question,
    )

    result = subprocess.run(
        ["claude", "-p", prompt],
        capture_output=True,
        text=True,
        timeout=90,
    )

    if result.returncode != 0:
        raise RuntimeError(f"Claude subprocess error:\n{result.stderr.strip()}")

    output = result.stdout.strip()

    # Strip markdown code fences if Claude wraps the SQL
    if output.startswith("```"):
        lines = output.splitlines()
        output = "\n".join(
            line for line in lines if not line.startswith("```")
        ).strip()

    return output


NEWS_KEYWORDS = {"news", "headline", "headlines", "latest", "trending", "today", "techcrunch"}

def is_news_request(question: str) -> bool:
    words = set(question.lower().split())
    return bool(words & NEWS_KEYWORDS)


def get_news(question: str) -> str:
    prompt = (
        f"The user asked: '{question}'\n\n"
        "Fetch https://techcrunch.com/feed/ and return only the relevant news headlines as a clean numbered markdown list. "
        "Format each item as: `1. [headline](url)` using the actual article URL. "
        "No extra commentary, just the list."
    )

    result = subprocess.run(
        ["claude", "-p", prompt, "--allowedTools", "WebFetch"],
        capture_output=True,
        text=True,
        timeout=90,
    )

    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip())

    return result.stdout.strip()

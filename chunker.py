import re


SQL_KEYWORDS = {
    "CREATE", "TABLE", "PRIMARY", "FOREIGN", "UNIQUE",
    "INDEX", "CONSTRAINT", "KEY", "CHECK", "DEFAULT",
}


def parse_ddl_to_chunks(ddl: str) -> list[dict]:
    table_match = re.search(r"CREATE\s+TABLE\s+(\w+)", ddl, re.IGNORECASE)
    if not table_match:
        raise ValueError("No CREATE TABLE statement found in DDL")
    table_name = table_match.group(1)

    # Match lines like:  col_name  TYPE  ,  -- comment
    col_pattern = re.compile(
        r"^\s{2,}(\w+)\s+([\w]+(?:\(\d+(?:,\s*\d+)?\))?)\s*,?\s*(?:--\s*(.+))?$"
    )

    chunks = []
    for line in ddl.splitlines():
        m = col_pattern.match(line)
        if not m:
            continue
        col_name = m.group(1)
        if col_name.upper() in SQL_KEYWORDS:
            continue

        col_type = m.group(2)
        description = m.group(3).strip() if m.group(3) else ""

        chunks.append({
            "chunk_id": f"{table_name}__{col_name}",
            "table": table_name,
            "column": col_name,
            "type": col_type,
            "text": (
                f"Table: {table_name}. "
                f"Column: {col_name} ({col_type}). "
                f"Description: {description or 'no description provided'}."
            ),
            "metadata": {
                "table": table_name,
                "column": col_name,
                "type": col_type,
                "description": description,
            },
        })

    if not chunks:
        raise ValueError(f"No columns parsed from DDL for table '{table_name}'")

    return chunks


def parse_ddl_file(path: str) -> list[dict]:
    with open(path, "r") as f:
        return parse_ddl_to_chunks(f.read())

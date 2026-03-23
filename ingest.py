"""
Run once to parse DDL files, embed column chunks, and store in ChromaDB.

Usage:
    uv run python ingest.py                          # default DDL file
    uv run python ingest.py path/to/schema.sql       # custom DDL file
"""

import sys
from chunker import parse_ddl_file
from embedder import embed_documents
from store import upsert_chunks, collection_count

DEFAULT_DDL = "my_input_ddl.sql"


def ingest(ddl_path: str) -> None:
    print(f"Parsing DDL: {ddl_path}")
    chunks = parse_ddl_file(ddl_path)
    print(f"Found {len(chunks)} columns → generating embeddings...")

    texts = [c["text"] for c in chunks]
    embeddings = embed_documents(texts)

    upsert_chunks(chunks, embeddings)
    print(f"Done. Total chunks in ChromaDB: {collection_count()}")


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_DDL
    ingest(path)

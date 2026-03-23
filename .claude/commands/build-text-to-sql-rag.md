# Build a Text-to-SQL RAG Pipeline

Build a complete Text-to-SQL RAG system from a DDL file. The pipeline uses column-level semantic chunking, mixedbread embeddings, ChromaDB as the vector store, Claude Code as the LLM via subprocess, Redshift for query execution, and Streamlit as the UI.

## Tech Stack
- **Embeddings**: `sentence-transformers` with `mixedbread-ai/mxbai-embed-large-v1`
- **Vector DB**: ChromaDB (persistent, local)
- **LLM**: Claude Code via `subprocess` (`claude -p`)
- **Database**: Amazon Redshift via `redshift-connector`
- **UI**: Streamlit multi-page (presentation + demo)
- **Package manager**: `uv`

## Project Structure to Create
```
chunker.py          — parse DDL → one chunk per column
embedder.py         — sentence-transformers wrapper (mxbai with query prefix)
store.py            — ChromaDB upsert + cosine similarity search
ingest.py           — one-time script: DDL → embed → store in ChromaDB
llm.py              — SQL generation + news fetch via Claude subprocess
db.py               — Redshift connection + query execution
app.py              — landing page (presentation via Google Slides embed)
pages/demo.py       — Text-to-SQL demo app
.streamlit/secrets.toml  — Redshift credentials (git-ignored)
.gitignore          — ignore chroma_db/, .venv/, .streamlit/secrets.toml
```

## pyproject.toml Dependencies
```toml
dependencies = [
    "numpy<2.0",
    "sentence-transformers",
    "chromadb",
    "streamlit>=1.35.0",
    "redshift-connector>=2.0.0",
]
```

## Chunking Strategy
- Parse DDL line by line using regex
- One chunk per column — scales to tables with 200-300+ columns
- Each chunk text format: `"Table: {table}. Column: {col} ({type}). Description: {comment}."`
- Inline SQL `--` comments become the column description
- `chunk_id` = `{table_name}__{column_name}` for upsert idempotency

## Embedding Strategy
- Model: `mixedbread-ai/mxbai-embed-large-v1` (1024 dims, cosine similarity)
- Documents (chunks): embed as-is, `normalize_embeddings=True`
- Queries: prefix with `"Represent this sentence for searching relevant passages: "`
- Lazy model loading — model loads on first use, not import

## ChromaDB Setup
- Persistent client at `./chroma_db/`
- Collection with `{"hnsw:space": "cosine"}`
- Use `upsert` so re-running ingest is safe (no duplicates)

## LLM Design (llm.py)
Two modes based on intent detection:

**SQL generation** — RAG → Claude → PostgreSQL query:
- Prompt includes: full DDL, top-k retrieved columns with relevance scores, user question
- Strict instruction: return ONLY raw SQL, no explanation
- Strip markdown code fences from Claude's response

**News fetch** — Claude uses MCP WebFetch tool:
- Detects news intent via keyword matching (`news`, `headline`, `latest`, `trending`, etc.)
- Prompt asks Claude to fetch TechCrunch RSS and return numbered markdown list with clickable `[title](url)` links
- Pass `--allowedTools WebFetch` to subprocess so no permission prompt is needed:
```python
subprocess.run(["claude", "-p", prompt, "--allowedTools", "WebFetch"], ...)
```

## Database (db.py)
- Connects to Redshift using `st.secrets["redshift"]`
- Returns `(columns, rows)` tuple
- Single value result → display prominently as large text
- Multiple rows → display as `st.dataframe`
- On failure → show `"Wasn't able to get the result, please try again later."` (no raw error)

## Redshift Credentials (.streamlit/secrets.toml)
```toml
[redshift]
host     = "your-cluster.region.redshift.amazonaws.com"
database = "your_database"
port     = "5439"
user     = "your_user"
password = "your_password"
```

## Streamlit Multi-Page Structure
- **`app.py`** (landing page): Google Slides presentation embedded via `components.iframe()`
  - Replace `YOUR_PRESENTATION_ID` with actual ID from Google Slides → Share → Publish to web → Embed
  - "Try the Demo →" link at the bottom navigates to demo page
- **`pages/demo.py`**: Text-to-SQL demo with centered input, routes to SQL or news based on intent

Hide sidebar nav and remove padding on both pages:
```python
st.markdown("""
<style>
[data-testid='stSidebarNav'] { display: none; }
[data-testid='stSidebar']    { display: none; }
.block-container { padding: 2rem 6rem; }
</style>
""", unsafe_allow_html=True)
```

## Telemetry & Offline Config (set in each module, no .env needed)

**store.py** — disable ChromaDB telemetry:
```python
import os
os.environ["ANONYMIZED_TELEMETRY"] = "False"
```

**embedder.py** — control HuggingFace network calls:
```python
import os
os.environ.setdefault("HF_HUB_OFFLINE", "0")  # change to "1" after first model download
```

**Streamlit** — create `~/.streamlit/config.toml` globally:
```toml
[browser]
gatherUsageStats = false
```

## Run Order
```bash
uv sync                          # install deps
uv run python ingest.py          # parse DDL → embed → store (run once)
uv run streamlit run app.py      # launch UI
```

## Key Design Decisions
- **Column-level chunks** (not group-level) so large tables with 200-300 columns don't exceed embedding token limits
- **Cosine similarity** in ChromaDB for normalized mxbai vectors
- **Lazy model loading** so importing embedder doesn't trigger a 500MB download
- **Idempotent ingestion** via `upsert` — safe to re-run when DDL changes
- **Multiple DDL files** supported — just run `uv run python ingest.py path/to/other.sql` for each table
- **Intent routing** in demo — same input box handles both SQL queries and news requests
- **`--allowedTools WebFetch`** passed to Claude subprocess to pre-authorize MCP fetch without interactive prompt
- **Redshift credentials** in `.streamlit/secrets.toml` (Streamlit-native secret management, git-ignored)

## Extending for External Documentation
If DDL lacks `--` comments but you have external docs (markdown, CSV data dictionary, DB catalog):
1. Parse DDL → raw chunks (column name + type only)
2. Load external docs → `{column_name: description}` map
3. Merge descriptions into `chunk["metadata"]["description"]` and `chunk["text"]`
4. Then embed and store as normal

import streamlit as st
from pathlib import Path
from embedder import embed_query
from store import search
from llm import generate_sql, get_news, is_news_request
from db import execute_query

DDL_PATH = "my_input_ddl.sql"

st.set_page_config(page_title="Text-to-SQL RAG", page_icon="🗄️", layout="wide")
st.markdown("""
<style>
[data-testid='stSidebarNav'] { display: none; }
[data-testid='stSidebar']    { display: none; }
.block-container { padding: 2rem 6rem; }
textarea { font-size: 1.1rem !important; }
.result-value { font-size: 2.5rem; font-weight: bold; text-align: center; padding: 1.5rem; }
</style>
""", unsafe_allow_html=True)

# Header
st.markdown("<h1 style='text-align:center; margin-bottom:0;'>Text-to-SQL</h1>", unsafe_allow_html=True)
st.markdown("<br>", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# Centered input
_, col, _ = st.columns([1, 3, 1])
with col:
    st.markdown("<p style='color:gray; margin-bottom:4px;'>Ask your question</p>", unsafe_allow_html=True)
    question = st.text_area(
        label="question",
        label_visibility="collapsed",
        placeholder="e.g. What is the average fare amount by payment type?",
        height=120,
    )
    run = st.button("Get Result", type="primary", use_container_width=True, disabled=not question)

st.markdown("<br>", unsafe_allow_html=True)

if run and question:
    _, col, _ = st.columns([1, 3, 1])
    with col:
        if is_news_request(question):
            # News intent → Claude fetches via MCP
            with st.spinner("Fetching latest news..."):
                try:
                    news = get_news(question)
                    st.markdown(news)
                except Exception:
                    st.info("Wasn't able to get the news, please try again later.")

        else:
            # SQL intent → RAG pipeline
            with st.spinner("Searching schema..."):
                try:
                    q_vec = embed_query(question)
                    hits = search(q_vec, n_results=8)
                except Exception as e:
                    st.error(f"Retrieval failed: {e}")
                    st.stop()

            with st.spinner("Generating SQL..."):
                try:
                    ddl = Path(DDL_PATH).read_text()
                    sql = generate_sql(question, hits, ddl)
                except Exception as e:
                    st.error(f"SQL generation failed: {e}")
                    st.stop()

            with st.spinner("Running query..."):
                try:
                    columns, rows = execute_query(sql)
                except Exception:
                    st.info("Wasn't able to get the result, please try again later.")
                    st.stop()

            if len(rows) == 1 and len(rows[0]) == 1:
                st.markdown(
                    f"<div class='result-value'>{rows[0][0]}</div>",
                    unsafe_allow_html=True,
                )
            else:
                import pandas as pd
                st.dataframe(pd.DataFrame(rows, columns=columns), use_container_width=True)

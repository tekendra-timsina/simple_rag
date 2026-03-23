import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="LLM & Context Engineering", layout="wide")

st.markdown("""
<style>
[data-testid='stSidebarNav'] { display: none; }
[data-testid='stSidebar'] { display: none; }
.block-container { padding-left: 1rem; padding-right: 1rem; padding-top: 1rem; }
</style>
""", unsafe_allow_html=True)
GOOGLE_SLIDES_URL = "https://docs.google.com/presentation/d/1xsLfx0rNXmHer-OBWb51yg0NCR8i1HbIVwN6eL6VG8s/embed?start=false&loop=false&delayms=3000"

components.iframe(GOOGLE_SLIDES_URL, height=720)

st.divider()
st.page_link("pages/demo.py", label="Try the Demo →", icon="🗄️")

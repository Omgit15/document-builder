import sys
import os
import streamlit as st

# -------------------------------
# PATH SETUP
# -------------------------------
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, BASE_DIR)

# -------------------------------
# IMPORTS
# -------------------------------
from rag.builder.template_document_builder import generate_document
from rag.data_loader.excel_loader import (
    load_projects_from_excel,
    get_project_list,
    get_project_context
)

# -------------------------------
# PAGE CONFIG
# -------------------------------
st.set_page_config(page_title="GenAI IPP Builder", layout="wide")

# -------------------------------
# CSS
# -------------------------------
st.markdown("""
<style>
.main .block-container {
    max-width: 100%;
    padding: 1rem 2rem;
}

.stApp {
    background-color: #0b1f3a;
}

body {
    color: #e2e8f0;
}

.main-header {
    font-size: 40px;
    font-weight: 700;
    text-align: center;
    color: white;
}

.sub-text {
    text-align: center;
    color: #cbd5e1;
}

/* NAV BUTTONS */
.stButton > button {
    border-radius: 25px;
    padding: 10px 20px;
    background-color: #1e3a5f;
    color: white;
    border: none;
}

.stButton > button:hover {
    background-color: #00c2a8;
    color: black;
}
</style>
""", unsafe_allow_html=True)

# -------------------------------
# SESSION STATE
# -------------------------------
if "active_tab" not in st.session_state:
    st.session_state.active_tab = "Project"

if "context" not in st.session_state:
    st.session_state.context = {}

# -------------------------------
# LOAD DATA
# -------------------------------
df = load_projects_from_excel("data/newpar/ipms_dump.xlsx")
project_list = get_project_list(df)

# -------------------------------
# HEADER
# -------------------------------
st.markdown("""
<div style="text-align:center;margin-bottom:10px;">
    <div style="font-size:40px;font-weight:700;color:white;">
        GenAI IPP Document Builder
    </div>
</div>
""", unsafe_allow_html=True)

# -------------------------------
# NAVIGATION
# -------------------------------
left, c1, c2, c3, c4, right = st.columns([2,1,1,1,1,2])

if c1.button("Project"):
    st.session_state.active_tab = "Project"

if c2.button("Context"):
    st.session_state.active_tab = "Context"

if c3.button("Generate"):
    st.session_state.active_tab = "Generate"

if c4.button("Review"):
    st.session_state.active_tab = "Review"

# =========================================================
# PROJECT TAB
# =========================================================
if st.session_state.active_tab == "Project":

    selected_project = st.selectbox(
        "Choose Project",
        project_list,
        index=None,
        placeholder="Select a project..."
    )

    if selected_project:

        context = get_project_context(df, selected_project)
        st.session_state.context = context

        st.markdown("""
<div style="
background:#1e3a5f;
padding:12px;
border-radius:8px;
color:white;
font-weight:500;
margin-top:10px;
">
Project data loaded
</div>
""", unsafe_allow_html=True)

        # -------------------------------
        # CLEAN HTML UI (FIXED)
        # -------------------------------
        html = f"""<div style="background:#f8fafc;border-radius:12px;padding:25px;margin-top:20px;font-family:Arial;">

<div style="font-size:14px;color:#666;">Project Overview</div>

<div style="font-size:24px;font-weight:700;color:#111;margin-bottom:20px;">
{context.get('project_name')}
</div>

<div style="display:grid;grid-template-columns:1fr 2fr;row-gap:12px;column-gap:20px;">

<div style="color:#555;">Customer</div>
<div style="color:#111;">{context.get('customer') or '-'}</div>

<div style="color:#555;">Criticality</div>
<div style="color:#111;">{context.get('criticality') or '-'}</div>

<div style="color:#555;">Domain</div>
<div style="color:#111;">{context.get('domain')}</div>

<div style="color:#555;">Delivery Model</div>
<div style="color:#111;">{context.get('delivery_model')}</div>

<div style="color:#555;">Team Size</div>
<div style="color:#111;">{context.get('team_size')}</div>

<div style="color:#555;">Process Category</div>
<div style="color:#111;">{context.get('process_category')}</div>

</div>

<div style="margin-top:25px;">
<div style="font-weight:600;color:#333;margin-bottom:8px;">Project Scope</div>
<div style="background:#ffffff;padding:15px;border-radius:8px;color:#333;">
{context.get('project_scope')}
</div>
</div>

</div>"""

        st.markdown(html, unsafe_allow_html=True)

# =========================================================
# CONTEXT TAB
# =========================================================
elif st.session_state.active_tab == "Context":

    if not st.session_state.context:
        st.warning("Select project first")
    else:
        st.text_area("Additional Context")

# =========================================================
# GENERATE TAB
# =========================================================
elif st.session_state.active_tab == "Generate":

    if not st.session_state.context:
        st.warning("Complete previous steps first")
    else:
        col1, col2, col3 = st.columns([1, 2, 1])

        with col2:
            if st.button("Generate IPP Document"):
                with st.spinner("Generating document..."):
                    generate_document(st.session_state.context)
                st.success("Document Generated")

# =========================================================
# REVIEW TAB
# =========================================================
elif st.session_state.active_tab == "Review":

    st.write("Review section coming soon...")
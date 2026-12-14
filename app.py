
import streamlit as st
from pathlib import Path

from pr_reviewer.ast_analyzer import scan_directory

st.set_page_config(
    page_title="Automated PR Reviewer",
    page_icon="🔍",
    layout="wide"
)


st.markdown("""
<style>

/* Import modern font */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

/* Main application */
.stApp {
    background: linear-gradient(135deg, #0b1120 0%, #111c33 55%, #16243d 100%);
    font-family: 'Inter', sans-serif;
    color: #f1f5f9;
}

/* Main content */
.block-container {
    padding: 2.5rem 3rem 3rem 3rem;
    max-width: 1400px;
}

/* Main title */
h1 {
    color: #ffffff !important;
    font-size: 2.5rem !important;
    font-weight: 800 !important;
    letter-spacing: -1px;
    padding-bottom: 10px;
}

/* Section headings */
h2, h3 {
    color: #e2e8f0 !important;
    font-weight: 700 !important;
}

/* Paragraphs */
p, label {
    color: #cbd5e1 !important;
    font-size: 15px;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: #080f1e;
    border-right: 1px solid #263650;
}

[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2 {
    color: #ffffff !important;
}

/* Input fields */
.stTextInput input {
    background: #1e293b !important;
    color: #ffffff !important;
    border: 1px solid #334155 !important;
    border-radius: 10px !important;
    padding: 14px !important;
}

.stTextInput input:focus {
    border: 1px solid #38bdf8 !important;
    box-shadow: 0 0 0 2px rgba(56, 189, 248, 0.15) !important;
}

/* Buttons */
.stButton > button {
    background: linear-gradient(90deg, #2563eb, #06b6d4);
    color: white !important;
    border: none;
    border-radius: 10px;
    padding: 0.75rem 2rem;
    font-size: 15px;
    font-weight: 700;
    transition: all 0.3s ease;
    box-shadow: 0 4px 15px rgba(37, 99, 235, 0.25);
}

.stButton > button:hover {
    background: linear-gradient(90deg, #1d4ed8, #0891b2);
    transform: translateY(-2px);
    box-shadow: 0 6px 20px rgba(6, 182, 212, 0.3);
}

/* Metric cards */
[data-testid="stMetric"] {
    background: linear-gradient(145deg, #1e293b, #172338);
    border: 1px solid #334155;
    border-radius: 15px;
    padding: 22px;
    box-shadow: 0 5px 15px rgba(0, 0, 0, 0.2);
    transition: transform 0.3s ease;
}

[data-testid="stMetric"]:hover {
    transform: translateY(-4px);
    border-color: #38bdf8;
}

[data-testid="stMetricLabel"] {
    color: #94a3b8 !important;
    font-weight: 600;
}

[data-testid="stMetricValue"] {
    color: #38bdf8 !important;
    font-size: 2rem !important;
    font-weight: 800;
}

/* Expander */
[data-testid="stExpander"] {
    background: #172338;
    border: 1px solid #334155;
    border-radius: 12px;
    margin-bottom: 12px;
    overflow: hidden;
}

[data-testid="stExpander"] summary {
    color: #e2e8f0 !important;
    font-weight: 600;
    padding: 12px;
}

[data-testid="stExpander"] summary:hover {
    color: #38bdf8 !important;
}

/* Code blocks */
.stCodeBlock {
    border: 1px solid #334155;
    border-radius: 10px;
    background: #080f1e;
}

/* Success message */
[data-testid="stAlert"] {
    border-radius: 12px;
    border: 1px solid #16a34a;
}

/* Horizontal separators */
hr {
    border-color: #334155;
}

/* Spinner */
.stSpinner > div {
    border-top-color: #38bdf8 !important;
}

/* Footer spacing */
footer {
    visibility: hidden;
}

/* Scrollbar */
::-webkit-scrollbar {
    width: 8px;
}

::-webkit-scrollbar-track {
    background: #0b1120;
}

::-webkit-scrollbar-thumb {
    background: #334155;
    border-radius: 10px;
}

::-webkit-scrollbar-thumb:hover {
    background: #38bdf8;
}

/* Responsive design */
@media (max-width: 768px) {
    .block-container {
        padding: 1.2rem;
    }

    h1 {
        font-size: 1.8rem !important;
    }
}

</style>
""", unsafe_allow_html=True)


st.title("Automated Code Documentation & PR Reviewer")
st.write("Analyze Python code and detect missing documentation.")

repo_path = st.text_input(
    "Project folder",
    value=str(Path.cwd())
)

if st.button("Analyze Project", type="primary"):

    repo = Path(repo_path)

    if not repo.exists() or not repo.is_dir():
        st.error("Invalid project directory.")

    else:
        with st.spinner("Analyzing Python files..."):
            results = scan_directory(repo)

        functions = [
            fn
            for file in results
            for fn in file.get("functions", [])
        ]

        missing = [
            fn for fn in functions
            if not fn["docstring"]
        ]

        col1, col2, col3 = st.columns(3)

        col1.metric("Total Functions", len(functions))
        col2.metric("Documented", len(functions) - len(missing))
        col3.metric("Missing Docstrings", len(missing))

        st.subheader("Missing Documentation")

        for fn in missing:
            with st.expander(fn["name"]):
                st.code(
                    fn["suggested_docstring"],
                    language="python"
                )

        st.success("Analysis completed!")

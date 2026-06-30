import streamlit as st
import anthropic
import pandas as pd
import json
import io
import os
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')
from dotenv import load_dotenv

# ── Load API key ──────────────────────────────────────────────────────────────
load_dotenv()
api_key = os.getenv("ANTHROPIC_API_KEY")

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="AI Data Analyst",
    page_icon="📊",
    layout="wide",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&family=DM+Sans:wght@300;400;500;600&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

/* Dark background */
.stApp {
    background: #0d0f14;
    color: #e8eaf0;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: #13161e !important;
    border-right: 1px solid #1e2230;
}

/* Header */
.main-header {
    font-family: 'Space Mono', monospace;
    font-size: 2rem;
    font-weight: 700;
    color: #00e5a0;
    letter-spacing: -0.5px;
    margin-bottom: 0;
}
.main-sub {
    color: #5a6070;
    font-size: 0.95rem;
    margin-top: 4px;
    margin-bottom: 2rem;
    font-family: 'Space Mono', monospace;
}

/* Cards */
.card {
    background: #13161e;
    border: 1px solid #1e2230;
    border-radius: 12px;
    padding: 1.4rem 1.6rem;
    margin-bottom: 1rem;
}
.card-title {
    font-family: 'Space Mono', monospace;
    font-size: 0.75rem;
    color: #00e5a0;
    text-transform: uppercase;
    letter-spacing: 1.5px;
    margin-bottom: 0.5rem;
}

/* Stat boxes */
.stat-row { display: flex; gap: 12px; margin-bottom: 1rem; flex-wrap: wrap; }
.stat-box {
    flex: 1; min-width: 100px;
    background: #0d0f14;
    border: 1px solid #1e2230;
    border-radius: 8px;
    padding: 0.8rem 1rem;
    text-align: center;
}
.stat-val {
    font-family: 'Space Mono', monospace;
    font-size: 1.4rem;
    color: #00e5a0;
    font-weight: 700;
}
.stat-lbl { font-size: 0.7rem; color: #5a6070; text-transform: uppercase; letter-spacing: 1px; }

/* Chat bubbles */
.bubble-user {
    background: #1a2535;
    border: 1px solid #1e3050;
    border-radius: 12px 12px 4px 12px;
    padding: 0.8rem 1.1rem;
    margin: 0.5rem 0;
    font-size: 0.95rem;
    color: #c8d8f0;
}
.bubble-ai {
    background: #0f1a14;
    border: 1px solid #0d2b1e;
    border-radius: 12px 12px 12px 4px;
    padding: 0.8rem 1.1rem;
    margin: 0.5rem 0;
    font-size: 0.95rem;
    color: #b0f0d0;
    white-space: pre-wrap;
}
.bubble-label {
    font-family: 'Space Mono', monospace;
    font-size: 0.65rem;
    text-transform: uppercase;
    letter-spacing: 1px;
    margin-bottom: 4px;
    opacity: 0.5;
}

/* Buttons */
.stButton > button {
    background: #00e5a0 !important;
    color: #0d0f14 !important;
    border: none !important;
    border-radius: 8px !important;
    font-family: 'Space Mono', monospace !important;
    font-size: 0.8rem !important;
    font-weight: 700 !important;
    letter-spacing: 0.5px !important;
    padding: 0.5rem 1.2rem !important;
    transition: opacity 0.2s !important;
}
.stButton > button:hover { opacity: 0.85 !important; }

/* File uploader */
[data-testid="stFileUploader"] {
    background: #13161e;
    border: 1.5px dashed #1e2230;
    border-radius: 12px;
    padding: 1rem;
}

/* Text input */
.stTextInput > div > div > input, .stTextArea textarea {
    background: #13161e !important;
    border: 1px solid #1e2230 !important;
    border-radius: 8px !important;
    color: #e8eaf0 !important;
    font-family: 'DM Sans', sans-serif !important;
}

/* Select box */
.stSelectbox > div > div {
    background: #13161e !important;
    border: 1px solid #1e2230 !important;
    border-radius: 8px !important;
    color: #e8eaf0 !important;
}

/* Divider */
hr { border-color: #1e2230 !important; }

/* DataFrame */
.stDataFrame { border-radius: 8px; overflow: hidden; }

/* Quick buttons strip */
.quick-btn-row { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 1rem; }
</style>
""", unsafe_allow_html=True)


# ── Helpers ───────────────────────────────────────────────────────────────────

def load_file(uploaded_file):
    """Read any supported file into a string + optional DataFrame."""
    name = uploaded_file.name
    ext  = name.rsplit(".", 1)[-1].lower()
    df   = None
    text = ""

    if ext == "csv":
       try:
            df = pd.read_csv(uploaded_file)
       except UnicodeDecodeError:
            uploaded_file.seek(0)
            df = pd.read_csv(uploaded_file, encoding='latin-1')
       text = df.to_string(max_rows=200)

    elif ext in ("xlsx", "xls"):
        df   = pd.read_excel(uploaded_file)
        text = df.to_string(max_rows=200)

    elif ext == "json":
        raw  = json.load(uploaded_file)
        text = json.dumps(raw, indent=2)[:8000]
        try:
            df = pd.json_normalize(raw) if isinstance(raw, list) else pd.json_normalize([raw])
        except Exception:
            df = None

    elif ext in ("txt",):
        text = uploaded_file.read().decode("utf-8", errors="ignore")[:8000]

    elif ext == "pdf":
        try:
            import pdfplumber
            with pdfplumber.open(uploaded_file) as pdf:
                text = "\n".join(p.extract_text() or "" for p in pdf.pages)[:8000]
        except ImportError:
            text = "⚠️ pdfplumber not installed. Run: pip install pdfplumber"

    elif ext == "docx":
        try:
            from docx import Document
            doc  = Document(uploaded_file)
            text = "\n".join(p.text for p in doc.paragraphs)[:8000]
        except ImportError:
            text = "⚠️ python-docx not installed. Run: pip install python-docx"

    else:
        text = f"Unsupported file type: .{ext}"

    return df, text, ext


def ask_claude(client, data_text, schema_text, question, history):
    """Send a question to Claude with full conversation history."""
    system = f"""You are an expert data analyst assistant.
The user has uploaded a dataset. Here is the schema / column info:
{schema_text}

Here is a sample / full extract of the data:
{data_text}

Guidelines:
- Answer the user's question clearly and concisely.
- If writing Python code, wrap it in ```python ... ``` blocks.
- Give insights, patterns, and recommendations where relevant.
- If asked to plot, write matplotlib code that saves the figure to 'chart.png'.
- Keep answers structured with bullet points where helpful.
"""
    messages = history + [{"role": "user", "content": question}]
    resp = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1500,
        system=system,
        messages=messages,
    )
    return resp.content[0].text


def try_run_code(code: str, df):
    """Attempt to execute extracted Python code and return output + chart path."""
    import traceback, contextlib

    output_buf = io.StringIO()
    local_vars = {"df": df, "pd": pd, "plt": plt}

    try:
        with contextlib.redirect_stdout(output_buf):
            exec(code, {}, local_vars)
        plt.savefig("chart.png", bbox_inches="tight", facecolor="#0d0f14")
        plt.close("all")
        return output_buf.getvalue(), "chart.png", None
    except Exception:
        plt.close("all")
        return output_buf.getvalue(), None, traceback.format_exc()


def extract_code(text: str):
    """Pull out the first ```python ... ``` block from a response."""
    if "```python" in text:
        start = text.index("```python") + 9
        end   = text.index("```", start)
        return text[start:end].strip()
    return None


# ── Session state ─────────────────────────────────────────────────────────────
if "history"    not in st.session_state: st.session_state.history    = []
if "chat_log"   not in st.session_state: st.session_state.chat_log   = []
if "df"         not in st.session_state: st.session_state.df         = None
if "data_text"  not in st.session_state: st.session_state.data_text  = ""
if "schema_text"not in st.session_state: st.session_state.schema_text= ""
if "file_name"  not in st.session_state: st.session_state.file_name  = ""


# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown('<div class="main-header" style="font-size:1.2rem;">📊 AI Data Analyst</div>', unsafe_allow_html=True)
    st.markdown('<div class="main-sub" style="font-size:0.75rem;">Powered by Claude</div>', unsafe_allow_html=True)
    st.markdown("---")

    uploaded = st.file_uploader(
        "Upload your file",
        type=["csv", "xlsx", "xls", "json", "txt", "pdf", "docx"],
        help="Supported: CSV, Excel, JSON, TXT, PDF, Word"
    )

    if uploaded and uploaded.name != st.session_state.file_name:
        with st.spinner("Reading file…"):
            df, data_text, ext = load_file(uploaded)
            st.session_state.df          = df
            st.session_state.data_text   = data_text
            st.session_state.file_name   = uploaded.name
            st.session_state.schema_text = (
                f"Columns & types:\n{df.dtypes.to_string()}\n\nShape: {df.shape}"
                if df is not None else "Non-tabular document."
            )
            st.session_state.history  = []
            st.session_state.chat_log = []
        st.success(f"✅ Loaded: {uploaded.name}")

    if st.session_state.file_name:
        st.markdown("---")
        st.markdown(f'<div class="card-title">Active File</div>', unsafe_allow_html=True)
        st.markdown(f"`{st.session_state.file_name}`")

        if st.session_state.df is not None:
            df = st.session_state.df
            st.markdown('<div class="stat-row">'
                        f'<div class="stat-box"><div class="stat-val">{df.shape[0]:,}</div><div class="stat-lbl">Rows</div></div>'
                        f'<div class="stat-box"><div class="stat-val">{df.shape[1]}</div><div class="stat-lbl">Cols</div></div>'
                        f'<div class="stat-box"><div class="stat-val">{df.isnull().sum().sum()}</div><div class="stat-lbl">Nulls</div></div>'
                        '</div>', unsafe_allow_html=True)

        if st.button("🗑 Clear Chat"):
            st.session_state.history  = []
            st.session_state.chat_log = []
            st.rerun()

    st.markdown("---")
    st.markdown('<div class="card-title">API Key</div>', unsafe_allow_html=True)
    manual_key = st.text_input("Override (optional)", type="password", placeholder="sk-ant-...")
    final_key  = manual_key.strip() if manual_key.strip() else api_key


# ── Main area ─────────────────────────────────────────────────────────────────
st.markdown('<div class="main-header">AI Data Analyst</div>', unsafe_allow_html=True)
st.markdown('<div class="main-sub">// upload a file → ask anything → get instant insights</div>', unsafe_allow_html=True)

if not st.session_state.file_name:
    st.info("👈 Upload a file from the sidebar to get started.")
    st.stop()

# ── Dataset preview ───────────────────────────────────────────────────────────
if st.session_state.df is not None:
    with st.expander("📋 Preview Dataset", expanded=False):
        st.dataframe(st.session_state.df.head(50), use_container_width=True)

# ── Quick analysis buttons ────────────────────────────────────────────────────
st.markdown('<div class="card-title" style="margin-bottom:8px;">Quick Analysis</div>', unsafe_allow_html=True)

quick_prompts = {
    "📝 Summarize":        "Give me a full summary of this dataset — what it contains, key stats, and notable patterns.",
    "🔍 Missing Values":   "Analyze missing values in this dataset. Which columns are affected and what do you recommend?",
    "📈 Top Trends":       "What are the top 3 trends or insights visible in this data?",
    "⚠️ Detect Outliers":  "Detect any outliers or anomalies in the numeric columns and explain them.",
    "🔗 Correlations":     "Which columns are most correlated with each other? Explain what that means.",
    "📊 Plot Bar Chart":   "Write matplotlib code to plot a bar chart of the most interesting column in this dataset.",
}

cols = st.columns(len(quick_prompts))
chosen_quick = None
for col, (label, prompt) in zip(cols, quick_prompts.items()):
    with col:
        if st.button(label, use_container_width=True):
            chosen_quick = prompt

# ── Chat history display ──────────────────────────────────────────────────────
if st.session_state.chat_log:
    st.markdown("---")
    for entry in st.session_state.chat_log:
        if entry["role"] == "user":
            st.markdown(f'<div class="bubble-label">You</div><div class="bubble-user">{entry["content"]}</div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="bubble-label">Claude</div><div class="bubble-ai">{entry["content"]}</div>', unsafe_allow_html=True)
            if entry.get("chart"):
                st.image(entry["chart"], use_container_width=True)

# ── Input ─────────────────────────────────────────────────────────────────────
st.markdown("---")
with st.container():
    user_input = st.text_area(
        "Ask anything about your data…",
        placeholder="e.g. Which product has the highest revenue? / Show me a trend over time / Find anomalies…",
        height=80,
        label_visibility="collapsed",
    )
    send_col, _ = st.columns([1, 5])
    with send_col:
        send_clicked = st.button("Send ➜", use_container_width=True)

# ── Process question ──────────────────────────────────────────────────────────
question = chosen_quick or (user_input.strip() if send_clicked and user_input.strip() else None)

if question:
    if not final_key:
        st.error("❌ No API key found. Add it to your .env file or paste it in the sidebar.")
        st.stop()

    client = anthropic.Anthropic(api_key=final_key)

    with st.spinner("Claude is thinking…"):
        try:
            answer = ask_claude(
                client,
                st.session_state.data_text,
                st.session_state.schema_text,
                question,
                st.session_state.history,
            )
        except Exception as e:
            st.error(f"API Error: {e}")
            st.stop()

    # Update histories
    st.session_state.history.append({"role": "user",      "content": question})
    st.session_state.history.append({"role": "assistant",  "content": answer})

    chart_path = None
    code = extract_code(answer)
    if code and st.session_state.df is not None:
        _, chart_path, err = try_run_code(code, st.session_state.df)

    st.session_state.chat_log.append({"role": "user",      "content": question})
    st.session_state.chat_log.append({"role": "assistant",  "content": answer, "chart": chart_path})

    st.rerun()
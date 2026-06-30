import streamlit as st
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import seaborn as sns
import io
import json

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Python Data Analyst",
    page_icon="🐍",
    layout="wide",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;600;700&family=IBM+Plex+Sans:wght@300;400;500;600&display=swap');

html, body, [class*="css"] {
    font-family: 'IBM Plex Sans', sans-serif;
}

.stApp {
    background: #f5f0e8;
    color: #1a1a2e;
}

[data-testid="stSidebar"] {
    background: #1a1a2e !important;
    border-right: 3px solid #e8c84a;
}

[data-testid="stSidebar"] * {
    color: #f5f0e8 !important;
}

.main-header {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 2.4rem;
    font-weight: 700;
    color: #1a1a2e;
    letter-spacing: -1px;
    line-height: 1;
}

.accent { color: #e8c84a; }

.main-sub {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.8rem;
    color: #7a7a8a;
    margin-top: 6px;
    margin-bottom: 2rem;
}

.section-title {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.7rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 2px;
    color: #7a7a8a;
    border-bottom: 2px solid #e8c84a;
    padding-bottom: 6px;
    margin-bottom: 1rem;
    margin-top: 1.5rem;
}

.stat-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; margin-bottom: 1.5rem; }
.stat-card {
    background: #1a1a2e;
    border-radius: 8px;
    padding: 1rem 1.2rem;
    position: relative;
    overflow: hidden;
}
.stat-card::after {
    content: '';
    position: absolute;
    bottom: 0; left: 0; right: 0;
    height: 3px;
    background: #e8c84a;
}
.stat-val {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 1.8rem;
    font-weight: 700;
    color: #e8c84a;
    line-height: 1;
}
.stat-lbl {
    font-size: 0.7rem;
    color: #8a8aa0;
    text-transform: uppercase;
    letter-spacing: 1px;
    margin-top: 4px;
}

.insight-box {
    background: #1a1a2e;
    border-left: 4px solid #e8c84a;
    border-radius: 0 8px 8px 0;
    padding: 0.8rem 1.1rem;
    margin: 0.4rem 0;
    font-size: 0.88rem;
    color: #d0d0e0;
}

.col-tag {
    display: inline-block;
    background: #e8c84a;
    color: #1a1a2e;
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.65rem;
    font-weight: 700;
    padding: 2px 8px;
    border-radius: 4px;
    margin: 2px;
}
.col-tag-num {
    background: #1a1a2e;
    color: #e8c84a;
    border: 1px solid #e8c84a;
}

.stButton > button {
    background: #1a1a2e !important;
    color: #e8c84a !important;
    border: 2px solid #e8c84a !important;
    border-radius: 6px !important;
    font-family: 'IBM Plex Mono', monospace !important;
    font-size: 0.75rem !important;
    font-weight: 600 !important;
    letter-spacing: 0.5px !important;
    transition: all 0.2s !important;
}
.stButton > button:hover {
    background: #e8c84a !important;
    color: #1a1a2e !important;
}

[data-testid="stFileUploader"] {
    background: #1a1a2e;
    border: 2px dashed #e8c84a;
    border-radius: 10px;
    padding: 0.5rem;
}

.stSelectbox > div > div {
    background: #f5f0e8 !important;
    border: 2px solid #1a1a2e !important;
    border-radius: 6px !important;
    font-family: 'IBM Plex Mono', monospace !important;
}

.stDataFrame { border-radius: 8px; overflow: hidden; }

.null-bar-wrap { background: #ddd8cc; border-radius: 4px; height: 8px; width: 100%; margin-top: 4px; }
.null-bar-fill { background: #e8c84a; border-radius: 4px; height: 8px; }

hr { border-color: #d8d0c0 !important; }
</style>
""", unsafe_allow_html=True)


# ── Helpers ───────────────────────────────────────────────────────────────────

def set_chart_style():
    plt.rcParams.update({
        'figure.facecolor': '#1a1a2e',
        'axes.facecolor':   '#1a1a2e',
        'axes.edgecolor':   '#3a3a5e',
        'axes.labelcolor':  '#d0d0e0',
        'xtick.color':      '#8a8aa0',
        'ytick.color':      '#8a8aa0',
        'text.color':       '#d0d0e0',
        'grid.color':       '#2a2a4e',
        'grid.linestyle':   '--',
        'grid.alpha':       0.5,
    })

ACCENT = '#e8c84a'
PALETTE = ['#e8c84a','#4ae8c8','#e84a7a','#4a7ae8','#c84ae8','#e8804a']


def load_file(uploaded_file):
    name = uploaded_file.name
    ext  = name.rsplit(".", 1)[-1].lower()
    df   = None

    if ext == "csv":
        raw = uploaded_file.read()
        for enc in ["utf-8", "latin-1", "cp1252", "iso-8859-1"]:
            try:
                df = pd.read_csv(io.BytesIO(raw), encoding=enc)
                break
            except Exception:
                continue

    elif ext in ("xlsx", "xls"):
        df = pd.read_excel(uploaded_file)

    elif ext == "json":
        raw = json.load(uploaded_file)
        try:
            df = pd.json_normalize(raw) if isinstance(raw, list) else pd.json_normalize([raw])
        except Exception:
            df = None

    return df


def get_summary(df):
    num_cols = df.select_dtypes(include=np.number).columns.tolist()
    cat_cols = df.select_dtypes(exclude=np.number).columns.tolist()
    null_counts = df.isnull().sum()
    null_cols = null_counts[null_counts > 0]
    dup_rows = df.duplicated().sum()
    return num_cols, cat_cols, null_cols, dup_rows


def plot_missing(df, null_cols):
    set_chart_style()
    fig, ax = plt.subplots(figsize=(8, max(3, len(null_cols) * 0.5)))
    pct = (null_cols / len(df) * 100).sort_values(ascending=True)
    bars = ax.barh(pct.index, pct.values, color=ACCENT, height=0.5)
    ax.set_xlabel("Missing %", color='#d0d0e0')
    ax.set_title("Missing Values by Column", color=ACCENT,
                 fontsize=12, fontweight='bold', pad=10)
    ax.set_xlim(0, 100)
    for bar, val in zip(bars, pct.values):
        ax.text(val + 1, bar.get_y() + bar.get_height()/2,
                f'{val:.1f}%', va='center', fontsize=8, color='#d0d0e0')
    fig.tight_layout()
    return fig


def plot_distributions(df, num_cols):
    set_chart_style()
    n = min(len(num_cols), 6)
    cols_to_plot = num_cols[:n]
    ncols = 3
    nrows = (n + ncols - 1) // ncols
    fig, axes = plt.subplots(nrows, ncols, figsize=(12, nrows * 3))
    axes = np.array(axes).flatten()
    for i, col in enumerate(cols_to_plot):
        data = df[col].dropna()
        axes[i].hist(data, bins=20, color=PALETTE[i % len(PALETTE)],
                     alpha=0.85, edgecolor='#1a1a2e')
        axes[i].set_title(col, fontsize=9, color=ACCENT, pad=6)
        axes[i].set_xlabel('')
    for j in range(i+1, len(axes)):
        axes[j].set_visible(False)
    fig.suptitle("Numeric Column Distributions", color=ACCENT,
                 fontsize=13, fontweight='bold', y=1.01)
    fig.tight_layout()
    return fig


def plot_correlation(df, num_cols):
    set_chart_style()
    corr = df[num_cols].corr()
    fig, ax = plt.subplots(figsize=(max(6, len(num_cols)), max(5, len(num_cols) - 1)))
    mask = np.triu(np.ones_like(corr, dtype=bool))
    cmap = sns.diverging_palette(220, 45, s=80, l=50, as_cmap=True)
    sns.heatmap(corr, mask=mask, cmap=cmap, center=0,
                annot=True, fmt=".2f", linewidths=0.5,
                linecolor='#1a1a2e', ax=ax,
                annot_kws={"size": 8, "color": "white"})
    ax.set_title("Correlation Matrix", color=ACCENT,
                 fontsize=13, fontweight='bold', pad=10)
    fig.tight_layout()
    return fig


def plot_outliers(df, num_cols):
    set_chart_style()
    n = min(len(num_cols), 6)
    cols_to_plot = num_cols[:n]
    ncols = 3
    nrows = (n + ncols - 1) // ncols
    fig, axes = plt.subplots(nrows, ncols, figsize=(12, nrows * 3))
    axes = np.array(axes).flatten()
    for i, col in enumerate(cols_to_plot):
        data = df[col].dropna()
        bp = axes[i].boxplot(data, patch_artist=True,
                             medianprops=dict(color='#1a1a2e', linewidth=2))
        bp['boxes'][0].set_facecolor(PALETTE[i % len(PALETTE)])
        axes[i].set_title(col, fontsize=9, color=ACCENT, pad=6)
        axes[i].set_xticks([])
    for j in range(i+1, len(axes)):
        axes[j].set_visible(False)
    fig.suptitle("Outlier Detection (Box Plots)", color=ACCENT,
                 fontsize=13, fontweight='bold', y=1.01)
    fig.tight_layout()
    return fig


def plot_top_categories(df, cat_cols):
    set_chart_style()
    cols_to_plot = [c for c in cat_cols if df[c].nunique() <= 20][:4]
    if not cols_to_plot:
        return None
    ncols = 2
    nrows = (len(cols_to_plot) + 1) // 2
    fig, axes = plt.subplots(nrows, ncols, figsize=(12, nrows * 3.5))
    axes = np.array(axes).flatten()
    for i, col in enumerate(cols_to_plot):
        counts = df[col].value_counts().head(10)
        axes[i].barh(counts.index.astype(str), counts.values,
                     color=PALETTE[i % len(PALETTE)], height=0.6)
        axes[i].set_title(col, fontsize=9, color=ACCENT, pad=6)
        axes[i].invert_yaxis()
    for j in range(i+1, len(axes)):
        axes[j].set_visible(False)
    fig.suptitle("Top Categories", color=ACCENT,
                 fontsize=13, fontweight='bold', y=1.01)
    fig.tight_layout()
    return fig


def detect_outliers_iqr(df, num_cols):
    results = []
    for col in num_cols:
        data = df[col].dropna()
        Q1, Q3 = data.quantile(0.25), data.quantile(0.75)
        IQR = Q3 - Q1
        lower, upper = Q1 - 1.5 * IQR, Q3 + 1.5 * IQR
        outliers = data[(data < lower) | (data > upper)]
        if len(outliers) > 0:
            results.append({
                "Column": col,
                "Outlier Count": len(outliers),
                "% of Data": f"{len(outliers)/len(df)*100:.1f}%",
                "Lower Bound": f"{lower:.2f}",
                "Upper Bound": f"{upper:.2f}",
            })
    return pd.DataFrame(results) if results else None


# ── Session State ─────────────────────────────────────────────────────────────
if "df"        not in st.session_state: st.session_state.df        = None
if "file_name" not in st.session_state: st.session_state.file_name = ""


# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style='font-family:"IBM Plex Mono",monospace; font-size:1.1rem;
                font-weight:700; color:#e8c84a; margin-bottom:4px;'>
        🐍 Python Analyst
    </div>
    <div style='font-size:0.7rem; color:#8a8aa0; margin-bottom:1.5rem;'>
        100% free · no API needed
    </div>
    """, unsafe_allow_html=True)

    uploaded = st.file_uploader(
        "Upload Dataset",
        type=["csv", "xlsx", "xls", "json"],
        help="CSV, Excel, or JSON"
    )

    if uploaded and uploaded.name != st.session_state.file_name:
        with st.spinner("Loading…"):
            df = load_file(uploaded)
            if df is not None:
                st.session_state.df        = df
                st.session_state.file_name = uploaded.name
                st.success(f"✅ {uploaded.name}")
            else:
                st.error("Could not read file.")

    if st.session_state.df is not None:
        df = st.session_state.df
        num_cols, cat_cols, null_cols, dup_rows = get_summary(df)
        st.markdown("---")
        st.markdown(f"""
        <div style='font-family:"IBM Plex Mono",monospace; font-size:0.65rem;
                    color:#8a8aa0; text-transform:uppercase; letter-spacing:1px;
                    margin-bottom:8px;'>File Stats</div>
        <div style='color:#e8c84a; font-family:"IBM Plex Mono",monospace;'>
            📋 {df.shape[0]:,} rows · {df.shape[1]} cols<br>
            🔢 {len(num_cols)} numeric · 🔤 {len(cat_cols)} categorical<br>
            ⚠️ {null_cols.sum()} nulls · 🔁 {dup_rows} duplicates
        </div>
        """, unsafe_allow_html=True)


# ── Main ──────────────────────────────────────────────────────────────────────
st.markdown('<div class="main-header">Python <span class="accent">Data</span> Analyst</div>', unsafe_allow_html=True)
st.markdown('<div class="main-sub">// 100% free · powered by pandas · no AI credits needed</div>', unsafe_allow_html=True)

if st.session_state.df is None:
    st.info("👈 Upload a CSV, Excel, or JSON file from the sidebar to begin.")
    st.stop()

df = st.session_state.df
num_cols, cat_cols, null_cols, dup_rows = get_summary(df)

# ── Overview Stats ────────────────────────────────────────────────────────────
st.markdown('<div class="stat-grid">'
            f'<div class="stat-card"><div class="stat-val">{df.shape[0]:,}</div><div class="stat-lbl">Total Rows</div></div>'
            f'<div class="stat-card"><div class="stat-val">{df.shape[1]}</div><div class="stat-lbl">Columns</div></div>'
            f'<div class="stat-card"><div class="stat-val">{null_cols.sum()}</div><div class="stat-lbl">Missing Values</div></div>'
            f'<div class="stat-card"><div class="stat-val">{dup_rows}</div><div class="stat-lbl">Duplicate Rows</div></div>'
            '</div>', unsafe_allow_html=True)

# ── Column Types ──────────────────────────────────────────────────────────────
st.markdown('<div class="section-title">Column Types</div>', unsafe_allow_html=True)
num_tags = " ".join([f'<span class="col-tag col-tag-num">{c}</span>' for c in num_cols])
cat_tags = " ".join([f'<span class="col-tag">{c}</span>'            for c in cat_cols])
st.markdown(f"**🔢 Numeric:** {num_tags if num_tags else 'None'}", unsafe_allow_html=True)
st.markdown(f"**🔤 Categorical:** {cat_tags if cat_tags else 'None'}", unsafe_allow_html=True)

# ── Analysis Tabs ─────────────────────────────────────────────────────────────
st.markdown('<div class="section-title">Analysis</div>', unsafe_allow_html=True)

tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "📋 Preview",
    "📊 Stats",
    "🔍 Missing Values",
    "📈 Distributions",
    "⚠️ Outliers",
    "🔗 Correlations",
])

# ── Tab 1: Preview ────────────────────────────────────────────────────────────
with tab1:
    st.markdown('<div class="section-title">Dataset Preview</div>', unsafe_allow_html=True)
    n_rows = st.slider("Rows to show", 5, min(200, len(df)), 20)
    st.dataframe(df.head(n_rows), width='stretch')

    if dup_rows > 0:
        st.markdown(f'<div class="insight-box">⚠️ Found <b>{dup_rows} duplicate rows</b> ({dup_rows/len(df)*100:.1f}% of data). Consider dropping them with <code>df.drop_duplicates()</code></div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="insight-box">✅ No duplicate rows found.</div>', unsafe_allow_html=True)

# ── Tab 2: Stats ──────────────────────────────────────────────────────────────
with tab2:
    st.markdown('<div class="section-title">Descriptive Statistics</div>', unsafe_allow_html=True)
    if num_cols:
        stats = df[num_cols].describe().T
        stats["skewness"] = df[num_cols].skew()
        st.dataframe(stats.style.format("{:.2f}"), width='stretch')

        st.markdown('<div class="section-title">Auto Insights</div>', unsafe_allow_html=True)
        for col in num_cols:
            skew = df[col].skew()
            mean = df[col].mean()
            std  = df[col].std()
            cv   = (std / mean * 100) if mean != 0 else 0
            if abs(skew) > 1:
                direction = "right (positive)" if skew > 0 else "left (negative)"
                st.markdown(f'<div class="insight-box">📐 <b>{col}</b> is heavily skewed {direction} (skew={skew:.2f}). Consider log transformation.</div>', unsafe_allow_html=True)
            if cv > 100:
                st.markdown(f'<div class="insight-box">📉 <b>{col}</b> has very high variability (CV={cv:.0f}%). Data is widely spread.</div>', unsafe_allow_html=True)
    else:
        st.info("No numeric columns found.")

# ── Tab 3: Missing Values ─────────────────────────────────────────────────────
with tab3:
    st.markdown('<div class="section-title">Missing Values Report</div>', unsafe_allow_html=True)
    if len(null_cols) == 0:
        st.success("✅ No missing values found in this dataset!")
    else:
        miss_df = pd.DataFrame({
            "Column":       null_cols.index,
            "Missing Count": null_cols.values,
            "Missing %":    (null_cols.values / len(df) * 100).round(2),
            "Recommendation": [
                "Drop column (too many nulls)" if p > 50
                else "Fill with median/mode" if p > 10
                else "Fill with forward fill or mean"
                for p in (null_cols.values / len(df) * 100)
            ]
        })
        st.dataframe(miss_df, width='stretch')

        fig = plot_missing(df, null_cols)
        st.pyplot(fig)
        plt.close('all')

# ── Tab 4: Distributions ──────────────────────────────────────────────────────
with tab4:
    st.markdown('<div class="section-title">Numeric Distributions</div>', unsafe_allow_html=True)
    if num_cols:
        fig = plot_distributions(df, num_cols)
        st.pyplot(fig)
        plt.close('all')
    else:
        st.info("No numeric columns to plot.")

    if cat_cols:
        st.markdown('<div class="section-title">Categorical Columns</div>', unsafe_allow_html=True)
        fig2 = plot_top_categories(df, cat_cols)
        if fig2:
            st.pyplot(fig2)
            plt.close('all')
        else:
            st.info("Categorical columns have too many unique values to plot meaningfully.")

# ── Tab 5: Outliers ───────────────────────────────────────────────────────────
with tab5:
    st.markdown('<div class="section-title">Outlier Detection (IQR Method)</div>', unsafe_allow_html=True)
    if num_cols:
        outlier_df = detect_outliers_iqr(df, num_cols)
        if outlier_df is not None:
            st.dataframe(outlier_df, width='stretch')
            for _, row in outlier_df.iterrows():
                st.markdown(f'<div class="insight-box">⚠️ <b>{row["Column"]}</b> has {row["Outlier Count"]} outliers ({row["% of Data"]} of data) outside range [{row["Lower Bound"]}, {row["Upper Bound"]}]</div>', unsafe_allow_html=True)
        else:
            st.success("✅ No outliers detected in any numeric column.")

        fig = plot_outliers(df, num_cols)
        st.pyplot(fig)
        plt.close('all')
    else:
        st.info("No numeric columns to analyze.")

# ── Tab 6: Correlations ───────────────────────────────────────────────────────
with tab6:
    st.markdown('<div class="section-title">Correlation Matrix</div>', unsafe_allow_html=True)
    if len(num_cols) >= 2:
        corr = df[num_cols].corr()
        fig = plot_correlation(df, num_cols)
        st.pyplot(fig)
        plt.close('all')

        st.markdown('<div class="section-title">Strong Correlations</div>', unsafe_allow_html=True)
        pairs = []
        for i in range(len(num_cols)):
            for j in range(i+1, len(num_cols)):
                val = corr.iloc[i, j]
                if abs(val) >= 0.5:
                    strength = "strong" if abs(val) >= 0.8 else "moderate"
                    direction = "positive" if val > 0 else "negative"
                    pairs.append((num_cols[i], num_cols[j], val, strength, direction))

        if pairs:
            for c1, c2, val, strength, direction in sorted(pairs, key=lambda x: abs(x[2]), reverse=True):
                st.markdown(f'<div class="insight-box">🔗 <b>{c1}</b> & <b>{c2}</b> have a {strength} {direction} correlation ({val:.2f})</div>', unsafe_allow_html=True)
        else:
            st.info("No strong correlations (≥ 0.5) found between columns.")
    else:
        st.info("Need at least 2 numeric columns for correlation analysis.")

# ── Custom Chart Builder ──────────────────────────────────────────────────────
st.markdown("---")
st.markdown('<div class="section-title">Custom Chart Builder</div>', unsafe_allow_html=True)

col1, col2, col3 = st.columns(3)
with col1:
    chart_type = st.selectbox("Chart Type", ["Bar", "Line", "Scatter", "Histogram", "Box"])
with col2:
    x_col = st.selectbox("X Axis", df.columns.tolist())
with col3:
    y_col = st.selectbox("Y Axis", df.columns.tolist(), index=min(1, len(df.columns)-1))

if st.button("📊 Generate Chart", width='content'):
    set_chart_style()
    fig, ax = plt.subplots(figsize=(10, 4))

    try:
        if chart_type == "Bar":
            data = df.groupby(x_col)[y_col].mean().sort_values(ascending=False).head(15)
            ax.bar(data.index.astype(str), data.values, color=ACCENT)
            ax.set_xlabel(x_col)
            ax.set_ylabel(f"Avg {y_col}")
            plt.xticks(rotation=45, ha='right')

        elif chart_type == "Line":
            ax.plot(df[x_col], df[y_col], color=ACCENT, linewidth=1.5)
            ax.set_xlabel(x_col)
            ax.set_ylabel(y_col)

        elif chart_type == "Scatter":
            ax.scatter(df[x_col], df[y_col], color=ACCENT, alpha=0.6, s=20)
            ax.set_xlabel(x_col)
            ax.set_ylabel(y_col)

        elif chart_type == "Histogram":
            ax.hist(df[x_col].dropna(), bins=25, color=ACCENT, edgecolor='#1a1a2e')
            ax.set_xlabel(x_col)
            ax.set_ylabel("Frequency")

        elif chart_type == "Box":
            ax.boxplot(df[y_col].dropna(), patch_artist=True,
                       boxprops=dict(facecolor=ACCENT),
                       medianprops=dict(color='#1a1a2e', linewidth=2))
            ax.set_ylabel(y_col)

        ax.set_title(f"{chart_type} Chart — {x_col} vs {y_col}", color=ACCENT,
                     fontsize=11, fontweight='bold')
        fig.tight_layout()
        st.pyplot(fig)
        plt.close('all')

    except Exception as e:
        st.error(f"Could not plot: {e}")
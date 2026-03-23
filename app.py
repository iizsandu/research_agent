"""
Streamlit UI for the AI Research Intelligence Agent.
Run with: streamlit run app.py
"""
import threading
import queue
import streamlit as st
import pandas as pd

from research_agent import config
from research_agent.models import ResearchReport
from research_agent.pipeline import run_with_report
from research_agent.report.report_generator import generate_report

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Research Intelligence Agent",
    page_icon="🔬",
    layout="wide",
)

# ── Styles ────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
.source-badge {
    display: inline-block;
    padding: 2px 8px;
    border-radius: 10px;
    font-size: 0.75rem;
    font-weight: 600;
    margin-right: 4px;
    background: #1e3a5f;
    color: #90caf9;
}
.score-bar-wrap { background: #1e1e2e; border-radius: 6px; height: 8px; }
.score-bar      { background: #4fc3f7; border-radius: 6px; height: 8px; }
.gap-item       { padding: 6px 12px; background: #2d1b1b; border-left: 3px solid #ef5350;
                  border-radius: 4px; margin-bottom: 6px; }
.trend-item     { padding: 6px 12px; background: #1b2d1b; border-left: 3px solid #66bb6a;
                  border-radius: 4px; margin-bottom: 6px; }
</style>
""", unsafe_allow_html=True)

# ── Header ────────────────────────────────────────────────────────────────────
st.title("🔬 Research Intelligence Agent")
st.caption("Retrieves, ranks, and synthesizes academic papers from multiple sources.")

# ── Sidebar config ────────────────────────────────────────────────────────────
with st.sidebar:
    st.header("⚙️ Settings")
    model = st.selectbox(
        "Cerebras Model",
        ["llama3.1-8b", "qwen-3-235b-instruct"],
        index=0 if config.CEREBRAS_MODEL == "llama3.1-8b" else 1,
        help="llama3.1-8b is faster (30 RPM). qwen-3-235b is more capable (10 RPM).",
    )
    top_n = st.slider("Top N papers", min_value=5, max_value=30, value=config.TOP_N_PAPERS)
    sources = st.multiselect(
        "Sources",
        ["semantic_scholar", "arxiv", "openalex", "core", "google_scholar"],
        default=config.SOURCES_ENABLED,
    )
    st.divider()
    st.caption(f"Model RPM: **{30 if model == 'llama3.1-8b' else 10}**")
    st.caption(f"MongoDB: `{config.MONGO_URI}`")

# ── Query input ───────────────────────────────────────────────────────────────
col1, col2 = st.columns([5, 1])
with col1:
    query = st.text_input(
        "Research query",
        placeholder='e.g. "news web scraping techniques"',
        label_visibility="collapsed",
    )
with col2:
    run_btn = st.button("🔍 Search", use_container_width=True, type="primary")

# ── Run pipeline ──────────────────────────────────────────────────────────────
if run_btn and query.strip():
    # Apply sidebar overrides to config at runtime
    config.CEREBRAS_MODEL = model
    config.TOP_N_PAPERS = top_n
    config.SOURCES_ENABLED = sources
    config.CEREBRAS_RPM = 30 if model == "llama3.1-8b" else 10

    # Progress UI
    progress_bar = st.progress(0, text="Starting pipeline...")
    status_box = st.empty()
    log_expander = st.expander("Pipeline log", expanded=False)
    log_lines = []

    STAGES = [
        "Expanding query",
        "Retrieving papers",
        "Deduplicating",
        "Scoring relevance",
        "Extracting insights",
        "Storing",
        "Synthesizing",
        "Gap analysis",
        "Done",
    ]

    def on_status(stage, detail):
        idx = next((i for i, s in enumerate(STAGES) if s == stage), 0)
        pct = int((idx / (len(STAGES) - 1)) * 100)
        progress_bar.progress(pct, text=f"**{stage}** — {detail}")
        log_lines.append(f"`{stage}` {detail}")
        with log_expander:
            st.markdown("\n\n".join(log_lines))

    # Run in main thread (Streamlit doesn't support background threads well)
    try:
        report: ResearchReport = run_with_report(query.strip(), status_callback=on_status)
        progress_bar.progress(100, text="✅ Done")
        st.session_state["report"] = report
        st.session_state["query"] = query.strip()
    except Exception as e:
        st.error(f"Pipeline failed: {e}")
        st.stop()

elif run_btn and not query.strip():
    st.warning("Please enter a query.")

# ── Render report ─────────────────────────────────────────────────────────────
if "report" in st.session_state:
    report: ResearchReport = st.session_state["report"]
    st.divider()

    # Summary metrics
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Papers found", len(report.top_papers))
    m2.metric("Research gaps", len(report.gaps))
    m3.metric("Common methods", len(report.trends.get("common_methods", [])))
    m4.metric("Trending approaches", len(report.trends.get("trending_approaches", [])))

    st.divider()
    tab1, tab2, tab3, tab4 = st.tabs(["📄 Papers", "📊 Comparison", "📈 Trends", "🚨 Gaps"])

    # ── Tab 1: Papers ─────────────────────────────────────────────────────────
    with tab1:
        for i, p in enumerate(report.top_papers, 1):
            with st.expander(f"{i}. {p.title} ({p.year or 'N/A'})", expanded=(i == 1)):
                c1, c2 = st.columns([3, 1])
                with c1:
                    authors = ", ".join(p.authors[:4]) + (" et al." if len(p.authors) > 4 else "")
                    st.caption(f"👤 {authors}")
                    st.markdown(f"[🔗 View paper]({p.url})")
                with c2:
                    st.markdown(f'<span class="source-badge">{p.source}</span>', unsafe_allow_html=True)
                    score_pct = int(p.relevance_score * 100)
                    st.markdown(
                        f'<div class="score-bar-wrap"><div class="score-bar" style="width:{score_pct}%"></div></div>'
                        f'<small>Relevance: {p.relevance_score:.3f}</small>',
                        unsafe_allow_html=True,
                    )

                st.markdown("**Abstract**")
                st.write(p.abstract[:600] + ("..." if len(p.abstract) > 600 else ""))

                ins = p.extracted_insights
                if ins:
                    st.markdown("**Extracted Insights**")
                    icol1, icol2 = st.columns(2)
                    with icol1:
                        st.markdown(f"🎯 **Problem:** {ins.get('problem', 'N/A')}")
                        st.markdown(f"🔬 **Method:** {ins.get('method', 'N/A')}")
                        st.markdown(f"📦 **Dataset:** {ins.get('dataset', 'N/A')}")
                    with icol2:
                        st.markdown(f"✅ **Results:** {ins.get('results', 'N/A')}")
                        st.markdown(f"⚠️ **Limitations:** {ins.get('limitations', 'N/A')}")

    # ── Tab 2: Comparison table ───────────────────────────────────────────────
    with tab2:
        rows = []
        for p in report.top_papers:
            ins = p.extracted_insights or {}
            rows.append({
                "Title": p.title[:60],
                "Year": p.year or "N/A",
                "Source": p.source,
                "Method": ins.get("method", "N/A")[:80],
                "Dataset": ins.get("dataset", "N/A")[:50],
                "Limitation": ins.get("limitations", "N/A")[:80],
                "Score": round(p.relevance_score, 3),
            })
        df = pd.DataFrame(rows)
        st.dataframe(df, use_container_width=True, hide_index=True)

    # ── Tab 3: Trends ─────────────────────────────────────────────────────────
    with tab3:
        trends = report.trends
        tc1, tc2, tc3 = st.columns(3)
        with tc1:
            st.subheader("Common Methods")
            for m in trends.get("common_methods", []):
                st.markdown(f'<div class="trend-item">🔬 {m}</div>', unsafe_allow_html=True)
        with tc2:
            st.subheader("Popular Datasets")
            for d in trends.get("popular_datasets", []):
                st.markdown(f'<div class="trend-item">📦 {d}</div>', unsafe_allow_html=True)
        with tc3:
            st.subheader("Trending Approaches")
            for t in trends.get("trending_approaches", []):
                st.markdown(f'<div class="trend-item">🚀 {t}</div>', unsafe_allow_html=True)

    # ── Tab 4: Research gaps ──────────────────────────────────────────────────
    with tab4:
        st.subheader("Identified Research Gaps")
        for gap in report.gaps:
            st.markdown(f'<div class="gap-item">🚨 {gap}</div>', unsafe_allow_html=True)

    # ── Download report ───────────────────────────────────────────────────────
    st.divider()
    md_report = generate_report(report)
    st.download_button(
        label="⬇️ Download Report (Markdown)",
        data=md_report,
        file_name=f"research_report_{report.query[:30].replace(' ', '_')}.md",
        mime="text/markdown",
        use_container_width=True,
    )

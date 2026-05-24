import streamlit as st
import uuid
import re
from agent import run_research, resume_with_feedback

st.set_page_config(page_title="NotebookLM Agent", page_icon="📚")
st.title("📚 NotebookLM Agent")
st.caption("Enter a topic — the agent will search the web and collect sources for you.")

# Session state init
if "thread_id" not in st.session_state:
    st.session_state.thread_id = str(uuid.uuid4())
if "stage" not in st.session_state:
    st.session_state.stage = "input"  # input → review → summary
if "sources_text" not in st.session_state:
    st.session_state.sources_text = ""
if "parsed_sources" not in st.session_state:
    st.session_state.parsed_sources = []
if "summary" not in st.session_state:
    st.session_state.summary = ""


def parse_sources(text: str) -> list[dict]:
    """Extract numbered sources from agent response."""
    sources = []
    blocks = re.split(r"\n(?=\[\d+\])", text.strip())
    for block in blocks:
        if not block.strip():
            continue
        title_match = re.search(r"Title:\s*(.+)", block)
        url_match = re.search(r"URL:\s*(\S+)", block)
        summary_match = re.search(r"Summary:\s*(.+)", block, re.DOTALL)
        if url_match:
            sources.append({
                "title": title_match.group(1).strip() if title_match else "Unknown",
                "url": url_match.group(1).strip(),
                "summary": summary_match.group(1).strip()[:200] if summary_match else "",
            })
    return sources


# ── Stage 1: Topic input ──────────────────────────────────────────────────────
if st.session_state.stage == "input":
    topic = st.text_input("🔍 Research topic:", placeholder="e.g. Quantum computing applications")
    if st.button("Start Research", disabled=not topic):
        with st.spinner("Agent is searching the web..."):
            result = run_research(topic, st.session_state.thread_id)
            st.session_state.sources_text = result
            st.session_state.parsed_sources = parse_sources(result)
            st.session_state.stage = "review"
        st.rerun()

# ── Stage 2: HITL — source review ────────────────────────────────────────────
elif st.session_state.stage == "review":
    st.subheader("📋 Review Sources")
    st.write("Select the sources you want to include in the summary:")

    sources = st.session_state.parsed_sources

    if sources:
        selected = []
        for i, src in enumerate(sources):
            checked = st.checkbox(
                f"**{src['title']}**  \n🔗 {src['url']}  \n_{src['summary']}_",
                value=True,
                key=f"src_{i}",
            )
            if checked:
                selected.append(src)

        if st.button("✅ Approve & Summarize", disabled=not selected):
            approved_text = "\n".join(
                [f"[{i+1}] {s['title']} — {s['url']}" for i, s in enumerate(selected)]
            )
            with st.spinner("Generating summary..."):
                summary = resume_with_feedback(approved_text, st.session_state.thread_id)
                st.session_state.summary = summary
                st.session_state.stage = "summary"
            st.rerun()
    else:
        # Fallback: show raw text if parsing failed
        st.text_area("Agent response:", st.session_state.sources_text, height=300)
        if st.button("✅ Approve all & Summarize"):
            with st.spinner("Generating summary..."):
                summary = resume_with_feedback(st.session_state.sources_text, st.session_state.thread_id)
                st.session_state.summary = summary
                st.session_state.stage = "summary"
            st.rerun()

# ── Stage 3: Summary ──────────────────────────────────────────────────────────
elif st.session_state.stage == "summary":
    st.subheader("📝 Research Summary")
    st.write(st.session_state.summary)

    if st.button("🔄 Start New Research"):
        for key in ["thread_id", "stage", "sources_text", "parsed_sources", "summary"]:
            del st.session_state[key]
        st.rerun()

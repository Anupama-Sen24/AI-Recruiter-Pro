"""
Page 6 – Resume Summary
Generate and view AI-powered 100-150 word recruiter-friendly summaries.
"""
import streamlit as st
from utils.ui import apply_theme, page_header, auth_guard, sidebar_branding
from utils.api import list_candidates, generate_summary, get_summary

st.set_page_config(page_title="Resume Summary | AI Recruiter Pro", page_icon="✍️", layout="wide")
apply_theme()
auth_guard()
sidebar_branding()

page_header(
    "✍️", "AI Resume Summary Generator",
    "Powered by Ollama · Llama 3 · Generates 100–150 word professional recruiter summaries"
)

# ── Candidate selector ────────────────────────────────────────────────────────
with st.spinner("Loading candidates…"):
    candidates = list_candidates(limit=200)

if not candidates:
    st.warning("No candidates available. Please upload resumes first.")
    st.stop()

labels = [
    f"{c.get('first_name', '')} {c.get('last_name', '')} ({str(c.get('id', ''))[:8]})"
    for c in candidates
]

col_sel, col_btn = st.columns([3, 1])
with col_sel:
    sel_label = st.selectbox("Select Candidate", labels, key="summary_cand_select")
with col_btn:
    st.markdown("<br>", unsafe_allow_html=True)
    load_existing = st.button("📖 Load Existing Summary", key="btn_load_summary")

sel_idx = labels.index(sel_label)
sel_id = str(candidates[sel_idx].get("id", ""))

# Load existing summary
if load_existing:
    with st.spinner("Loading summary…"):
        existing = get_summary(sel_id)
    if existing:
        st.session_state["current_summary"] = existing
        st.session_state["summary_candidate_id"] = sel_id
    else:
        st.info("No existing summary found. Generate one below.")

# ── Generate button ────────────────────────────────────────────────────────────
st.markdown("---")
col_gen, col_opt = st.columns([1, 2])
with col_gen:
    generate_btn = st.button("🤖 Generate AI Summary", key="btn_generate_summary", use_container_width=True)
with col_opt:
    st.markdown(
        """
        <div style="background:#1c2128; border:1px solid #30363d; border-radius:10px; padding:0.8rem 1.2rem; margin-top:0.1rem;">
          <span style="color:#8b949e; font-size:0.85rem;">
            ⚙️ Uses <b>Llama 3</b> via Ollama · Context-aware prompt · 100–150 words · Professional tone
          </span>
        </div>
        """,
        unsafe_allow_html=True,
    )

if generate_btn:
    with st.spinner("🤖 Llama 3 is crafting the perfect summary… (may take 30-60s)"):
        result = generate_summary(sel_id)

    if result:
        st.session_state["current_summary"] = result
        st.session_state["summary_candidate_id"] = sel_id
        st.success("Summary generated successfully!")
    else:
        st.error("Failed to generate summary. Ensure Ollama is running with Llama 3 model.")

# ── Display Summary ───────────────────────────────────────────────────────────
summary_data = st.session_state.get("current_summary")
if summary_data and st.session_state.get("summary_candidate_id") == sel_id:
    st.markdown("---")
    st.markdown("### 📝 Generated Summary")

    summary_text = summary_data.get("summary_text", summary_data.get("summary", ""))
    word_count = len(summary_text.split()) if summary_text else 0

    # Summary card
    st.markdown(
        f"""
        <div style="
            background: linear-gradient(135deg, #1c2128 0%, #161b22 100%);
            border: 1px solid #30363d;
            border-left: 4px solid #7c3aed;
            border-radius: 14px;
            padding: 2rem;
            margin: 1rem 0;
            position: relative;
        ">
          <div style="
              position: absolute; top: 1rem; right: 1.2rem;
              background: #7c3aed22; color: #a855f7;
              border: 1px solid #7c3aed44; border-radius: 20px;
              padding: 3px 10px; font-size: 0.78rem; font-weight: 600;
          ">
            {word_count} words
          </div>
          <div style="
              font-size: 1.05rem; line-height: 1.8;
              color: #e6edf3; font-style: italic;
          ">
            "{summary_text}"
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Copy button (using clipboard trick)
    col_copy, col_export, _ = st.columns([1, 1, 3])
    with col_copy:
        st.text_area(
            "Copy text:",
            value=summary_text,
            height=80,
            key="summary_copy_area",
            label_visibility="collapsed",
        )

    # Metadata
    if len(summary_data) > 1:
        with st.expander("📋 Full Response Metadata"):
            st.json(summary_data)

    # Word count progress bar
    st.markdown(f"**Word Count:** {word_count} / 150")
    progress = min(word_count / 150, 1.0)
    color = "normal" if 100 <= word_count <= 150 else "normal"
    st.progress(progress)
    if word_count < 100:
        st.caption("⚠️ Summary is shorter than the target 100 words. Regenerate for better results.")
    elif word_count > 150:
        st.caption("⚠️ Summary is longer than 150 words. Consider regenerating.")
    else:
        st.caption("✅ Summary is within the 100–150 word target.")

    # ── All summaries ──────────────────────────────────────────────────────
    st.markdown("---")
    st.markdown("### 📚 Bulk Summary Generator")
    st.caption("Generate summaries for multiple candidates at once.")

    if st.button("🔄 Generate for ALL Candidates", key="btn_bulk_summary"):
        total = len(candidates)
        prog = st.progress(0, text="Starting bulk generation…")
        successes = 0

        for i, c in enumerate(candidates):
            cid = str(c.get("id", ""))
            cname = f"{c.get('first_name','')} {c.get('last_name','')}".strip()
            prog.progress(int(i / total * 100), text=f"Processing {cname}…")

            res = generate_summary(cid)
            if res:
                successes += 1

        prog.progress(100, text="Done!")
        st.success(f"Generated {successes}/{total} summaries successfully.")

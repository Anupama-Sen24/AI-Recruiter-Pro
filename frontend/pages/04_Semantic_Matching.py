"""
Page 4 – Semantic Matching
Compute cosine similarity between resume embeddings and a job description.
"""
import streamlit as st
import pandas as pd
import plotly.express as px
from utils.ui import apply_theme, page_header, auth_guard, sidebar_branding, score_gauge_html, skill_badge
from utils.api import list_candidates, compute_match, batch_match

st.set_page_config(page_title="Semantic Matching | AI Recruiter Pro", page_icon="🎯", layout="wide")
apply_theme()
auth_guard()
sidebar_branding()

page_header(
    "🎯", "Semantic Resume-Job Matching",
    "Powered by all-MiniLM-L6-v2 · Sentence Transformers · Cosine Similarity"
)

# ── Mode tabs ─────────────────────────────────────────────────────────────────
tab_single, tab_batch = st.tabs(["🎯 Single Candidate Match", "⚡ Batch Match All Candidates"])

# ── Tab 1: Single Match ───────────────────────────────────────────────────────
with tab_single:
    st.markdown("### Match One Resume Against a Job Description")

    col_left, col_right = st.columns([1, 1])

    with col_left:
        st.markdown("#### 👤 Select Candidate")
        with st.spinner("Loading candidates…"):
            candidates = list_candidates(limit=200)

        if not candidates:
            st.warning("No candidates found. Please upload resumes first.")
        else:
            labels = [
                f"{c.get('first_name','')} {c.get('last_name','')} ({str(c.get('id',''))[:8]})"
                for c in candidates
            ]
            sel_label = st.selectbox("Candidate", labels, key="match_cand_select")
            sel_idx = labels.index(sel_label)
            sel_candidate = candidates[sel_idx]
            sel_id = str(sel_candidate.get("id", ""))

            # Show candidate preview
            skills = sel_candidate.get("skills", []) or []
            skill_names = [
                s.get("name", str(s)) if isinstance(s, dict) else str(s)
                for s in skills[:10]
            ]
            if skill_names:
                st.markdown("**Skills:**")
                st.markdown(
                    "".join(skill_badge(n) for n in skill_names),
                    unsafe_allow_html=True,
                )

    with col_right:
        st.markdown("#### 📋 Job Description")
        jd_text = st.text_area(
            "Paste the full job description",
            height=220,
            placeholder="We are looking for a Senior Python Developer with experience in FastAPI, PostgreSQL, Redis, Docker and AWS...",
            key="jd_single_input",
        )

    st.markdown("<br>", unsafe_allow_html=True)
    match_btn = st.button("🚀 Compute Match Score", key="btn_single_match", use_container_width=False)

    if match_btn:
        if not candidates:
            st.error("No candidates available.")
        elif not jd_text.strip():
            st.warning("Please enter a job description.")
        else:
            with st.spinner("Generating embeddings and computing cosine similarity…"):
                result = compute_match(sel_id, jd_text)

            if result:
                score = float(result.get("match_score", result.get("similarity_score", 0)))

                st.markdown("---")
                st.markdown("### 📊 Match Results")

                g_col, info_col = st.columns([1, 2])
                with g_col:
                    color = "#10b981" if score >= 75 else "#f59e0b" if score >= 50 else "#ef4444"
                    st.markdown(score_gauge_html(score, "Semantic Match Score"), unsafe_allow_html=True)

                with info_col:
                    verdict = "🟢 Strong Match" if score >= 75 else "🟡 Moderate Match" if score >= 50 else "🔴 Weak Match"
                    st.markdown(
                        f"""
                        <div style="background:#1c2128; border:1px solid #30363d;
                             border-radius:14px; padding:1.5rem;">
                          <h3 style="margin:0 0 0.5rem;">{verdict}</h3>
                          <table style="width:100%;">
                            <tr>
                              <td style="color:#8b949e; padding:0.3rem 0;">Candidate</td>
                              <td><b>{sel_label}</b></td>
                            </tr>
                            <tr>
                              <td style="color:#8b949e; padding:0.3rem 0;">Match Score</td>
                              <td><b style="font-size:1.4rem; color:{color};">{score:.1f}%</b></td>
                            </tr>
                            <tr>
                              <td style="color:#8b949e; padding:0.3rem 0;">Candidate ID</td>
                              <td><code>{result.get("candidate_id", sel_id)}</code></td>
                            </tr>
                            <tr>
                              <td style="color:#8b949e; padding:0.3rem 0;">Job ID</td>
                              <td><code>{result.get("job_id", "N/A")}</code></td>
                            </tr>
                          </table>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

                with st.expander("📋 Full API Response", expanded=False):
                    st.json(result)

# ── Tab 2: Batch Match ────────────────────────────────────────────────────────
with tab_batch:
    st.markdown("### Match ALL Candidates Against a Job Description")
    st.caption("Generates embeddings for all resumes and ranks them by cosine similarity.")

    jd_batch = st.text_area(
        "Paste job description for batch matching",
        height=180,
        placeholder="Senior Data Scientist with 5+ years experience in Python, TensorFlow, scikit-learn, SQL, MLOps, and cloud platforms...",
        key="jd_batch_input",
    )

    min_score = st.slider("Minimum match score to show", 0, 100, 40, key="min_score_slider")

    batch_btn = st.button("⚡ Run Batch Match", key="btn_batch_match")

    if batch_btn:
        if not jd_batch.strip():
            st.warning("Please enter a job description.")
        else:
            with st.spinner("Running batch semantic matching across all candidates… (this may take a moment)"):
                results = batch_match(jd_batch)

            if results:
                # Filter by min score
                results_filtered = [
                    r for r in results
                    if float(r.get("match_score", r.get("similarity_score", 0))) >= min_score
                ]

                st.success(f"✅ Matched {len(results)} candidates · {len(results_filtered)} above {min_score}% threshold")

                # Build dataframe
                rows = []
                for rank, r in enumerate(
                    sorted(results_filtered, key=lambda x: float(x.get("match_score", x.get("similarity_score", 0))), reverse=True),
                    1,
                ):
                    score = float(r.get("match_score", r.get("similarity_score", 0)))
                    rows.append({
                        "Rank": f"#{rank}",
                        "Candidate ID": str(r.get("candidate_id", "N/A"))[:12] + "…",
                        "Match Score": score,
                        "Score (%)": f"{score:.1f}%",
                        "Verdict": "🟢 Strong" if score >= 75 else "🟡 Moderate" if score >= 50 else "🔴 Weak",
                    })

                df = pd.DataFrame(rows)

                # Score bar chart
                fig = px.bar(
                    df.head(20),
                    x="Candidate ID",
                    y="Match Score",
                    color="Match Score",
                    color_continuous_scale=["#ef4444", "#f59e0b", "#10b981"],
                    range_color=[0, 100],
                    template="plotly_dark",
                    labels={"Match Score": "Similarity (%)"},
                )
                fig.add_hline(y=75, line_dash="dot", line_color="#10b981", annotation_text="Strong threshold (75%)")
                fig.add_hline(y=50, line_dash="dot", line_color="#f59e0b", annotation_text="Moderate threshold (50%)")
                fig.update_layout(
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    font_color="#e6edf3",
                    margin=dict(l=20, r=20, t=40, b=20),
                    coloraxis_showscale=False,
                )
                st.plotly_chart(fig, use_container_width=True)

                # Table
                st.dataframe(
                    df.drop(columns=["Match Score"]),
                    use_container_width=True,
                    hide_index=True,
                )
            else:
                st.warning("No results returned. Ensure candidates have their embeddings generated.")

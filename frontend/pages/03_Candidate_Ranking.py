"""
Page 3 – Candidate Ranking
Rank all candidates against a job using the weighted AI scoring engine.
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from utils.ui import apply_theme, page_header, auth_guard, sidebar_branding, score_gauge_html
from utils.api import get_all_scores, rank_candidates, list_candidates

st.set_page_config(page_title="Candidate Ranking | AI Recruiter Pro", page_icon="🏆", layout="wide")
apply_theme()
auth_guard()
sidebar_branding()

page_header("🏆", "Candidate Ranking Engine", "AI-powered weighted scoring: Skills 35% · Experience 25% · Projects 15% · Education 10% · Certs 10% · Achievements 5%")

# ── Scoring breakdown legend ──────────────────────────────────────────────────
with st.expander("📖 Scoring Methodology", expanded=False):
    legend_cols = st.columns(6)
    criteria = [
        ("🧠 Skills Match", "35%", "#7c3aed"),
        ("💼 Experience", "25%", "#3b82f6"),
        ("🚀 Projects", "15%", "#10b981"),
        ("🎓 Education", "10%", "#f59e0b"),
        ("📜 Certifications", "10%", "#ec4899"),
        ("🏅 Achievements", "5%", "#06b6d4"),
    ]
    for col, (label, pct, color) in zip(legend_cols, criteria):
        with col:
            st.markdown(
                f"""
                <div style="text-align:center; padding:0.8rem;
                     background:{color}15; border:1px solid {color}44;
                     border-radius:10px;">
                  <div style="font-size:1.3rem;">{label.split()[0]}</div>
                  <div style="font-size:1.3rem; font-weight:800; color:{color};">{pct}</div>
                  <div style="font-size:0.75rem; color:#8b949e;">
                    {" ".join(label.split()[1:])}
                  </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

st.markdown("---")

# ── Mode tabs ────────────────────────────────────────────────────────────────
tab_scores, tab_rank = st.tabs(["📊 View All Scores", "⚡ Rank by Job ID"])

# ── Tab 1: All Scores ────────────────────────────────────────────────────────
with tab_scores:
    st.markdown("### All Candidate Scores")

    col_load, col_sort, _ = st.columns([1, 1, 3])
    with col_load:
        load_scores = st.button("🔄 Load Scores", key="btn_load_all_scores")
    with col_sort:
        sort_col = st.selectbox(
            "Sort by",
            ["final_score", "skills_score", "experience_score", "education_score"],
            key="sort_col_select",
        )

    if load_scores or st.session_state.get("scores_loaded"):
        with st.spinner("Loading scores from database…"):
            scores = get_all_scores()
        st.session_state["scores_loaded"] = True
        st.session_state["scores_data"] = scores

    scores = st.session_state.get("scores_data", [])

    if scores:
        # Build dataframe
        rows = []
        for idx, s in enumerate(scores, 1):
            rows.append({
                "Rank": idx,
                "Candidate ID": str(s.get("resume_id", s.get("candidate_id", "N/A")))[:12] + "…",
                "Final Score": round(float(s.get("final_score", 0)), 1),
                "Skills": round(float(s.get("skills_score", 0)), 1),
                "Experience": round(float(s.get("experience_score", 0)), 1),
                "Projects": round(float(s.get("projects_score", 0)), 1),
                "Education": round(float(s.get("education_score", 0)), 1),
                "Certifications": round(float(s.get("certifications_score", 0)), 1),
                "Achievements": round(float(s.get("achievements_score", 0)), 1),
            })

        df = pd.DataFrame(rows).sort_values("Final Score", ascending=False)
        df.insert(0, "Rank", range(1, len(df) + 1))

        # Highlight top 3
        def highlight_top(row):
            if row["Rank"] == 1:
                return ["background-color: #7c3aed22"] * len(row)
            elif row["Rank"] == 2:
                return ["background-color: #3b82f622"] * len(row)
            elif row["Rank"] == 3:
                return ["background-color: #10b98122"] * len(row)
            return [""] * len(row)

        st.dataframe(
            df.style.apply(highlight_top, axis=1),
            use_container_width=True,
            hide_index=True,
        )

        # ── Charts ────────────────────────────────────────────────────────
        st.markdown("---")
        chart_col1, chart_col2 = st.columns(2)

        with chart_col1:
            st.markdown("#### 📊 Score Distribution")
            fig_hist = px.histogram(
                df, x="Final Score", nbins=20,
                color_discrete_sequence=["#7c3aed"],
                template="plotly_dark",
            )
            fig_hist.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font_color="#e6edf3",
                margin=dict(l=20, r=20, t=30, b=20),
            )
            st.plotly_chart(fig_hist, use_container_width=True)

        with chart_col2:
            st.markdown("#### 🕸️ Top 5 Radar Comparison")
            top5 = df.head(5)
            categories = ["Skills", "Experience", "Projects", "Education", "Certifications"]
            fig_radar = go.Figure()
            colors = ["#7c3aed", "#3b82f6", "#10b981", "#f59e0b", "#ec4899"]
            for i, (_, row) in enumerate(top5.iterrows()):
                vals = [row[c] for c in categories]
                vals += [vals[0]]  # close the polygon
                fig_radar.add_trace(go.Scatterpolar(
                    r=vals,
                    theta=categories + [categories[0]],
                    fill="toself",
                    name=row["Candidate ID"],
                    line_color=colors[i % len(colors)],
                    opacity=0.7,
                ))
            fig_radar.update_layout(
                polar=dict(
                    bgcolor="rgba(0,0,0,0)",
                    radialaxis=dict(visible=True, range=[0, 100], color="#8b949e"),
                    angularaxis=dict(color="#8b949e"),
                ),
                paper_bgcolor="rgba(0,0,0,0)",
                font_color="#e6edf3",
                showlegend=True,
                margin=dict(l=20, r=20, t=30, b=20),
            )
            st.plotly_chart(fig_radar, use_container_width=True)

        # ── Score breakdown bar ────────────────────────────────────────────
        st.markdown("#### 📈 Component Score Breakdown – Top 10")
        top10 = df.head(10)
        fig_stacked = px.bar(
            top10,
            x="Candidate ID",
            y=["Skills", "Experience", "Projects", "Education", "Certifications", "Achievements"],
            barmode="stack",
            color_discrete_sequence=["#7c3aed", "#3b82f6", "#10b981", "#f59e0b", "#ec4899", "#06b6d4"],
            template="plotly_dark",
        )
        fig_stacked.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font_color="#e6edf3",
            margin=dict(l=20, r=20, t=30, b=20),
            legend=dict(orientation="h", yanchor="bottom", y=1.02),
        )
        st.plotly_chart(fig_stacked, use_container_width=True)

    else:
        st.info("Click **Load Scores** to fetch candidate rankings from the database.")

# ── Tab 2: Rank by Job ID ─────────────────────────────────────────────────────
with tab_rank:
    st.markdown("### ⚡ Rank Candidates for a Specific Job")
    st.caption("The ranking engine will score all candidates who have been matched against the selected job.")

    job_id_input = st.text_input("Enter Job ID (UUID)", placeholder="e.g. 3fa85f64-5717-4562-b3fc-2c963f66afa6", key="job_id_rank")

    if st.button("🚀 Compute Rankings", key="btn_compute_rank"):
        if not job_id_input.strip():
            st.warning("Please enter a valid Job ID.")
        else:
            with st.spinner("Running AI ranking engine…"):
                ranked = rank_candidates(job_id_input.strip())

            if ranked:
                st.success(f"Ranked {len(ranked)} candidates!")
                rows = []
                for rank, c in enumerate(ranked, 1):
                    rows.append({
                        "Rank": f"#{rank}",
                        "Candidate ID": str(c.get("resume_id", "N/A"))[:12] + "…",
                        "Final Score": f"{c.get('final_score', 0):.1f} / 100",
                        "Skills": f"{c.get('skills_score', 0):.1f}",
                        "Experience": f"{c.get('experience_score', 0):.1f}",
                        "Projects": f"{c.get('projects_score', 0):.1f}",
                        "Education": f"{c.get('education_score', 0):.1f}",
                        "Certs": f"{c.get('certifications_score', 0):.1f}",
                    })
                df_ranked = pd.DataFrame(rows)
                st.dataframe(df_ranked, use_container_width=True, hide_index=True)

                # Gauge for top candidate
                top = ranked[0]
                col_g, col_info = st.columns([1, 2])
                with col_g:
                    st.markdown(
                        score_gauge_html(float(top.get("final_score", 0)), "Top Candidate Score"),
                        unsafe_allow_html=True,
                    )
                with col_info:
                    st.markdown(
                        f"""
                        **🥇 Top Ranked Candidate**
                        - **ID:** `{top.get('resume_id', 'N/A')}`
                        - **Final Score:** {top.get('final_score', 0):.1f} / 100
                        - **Skills Match:** {top.get('skills_score', 0):.1f}
                        - **Experience:** {top.get('experience_score', 0):.1f}
                        """,
                    )
            else:
                st.warning("No rankings returned. Ensure candidates have been matched against this Job ID first.")

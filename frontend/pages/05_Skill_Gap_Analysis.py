"""
Page 5 – Skill Gap Analysis
Compare candidate skills vs job requirements. Show missing skills + roadmap.
"""
import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
from utils.ui import apply_theme, page_header, auth_guard, sidebar_branding, skill_badge
from utils.api import list_candidates, analyze_gap

st.set_page_config(page_title="Skill Gap Analysis | AI Recruiter Pro", page_icon="🔬", layout="wide")
apply_theme()
auth_guard()
sidebar_branding()

page_header(
    "🔬", "Skill Gap Analysis",
    "Compare candidate skills vs job requirements · Get missing skills, courses & learning roadmap"
)

col_left, col_right = st.columns([1, 1])

with col_left:
    st.markdown("#### 👤 Select Candidate")
    with st.spinner("Loading candidates…"):
        candidates = list_candidates(limit=200)

    if not candidates:
        st.warning("No candidates available. Upload resumes first.")
        st.stop()

    labels = [
        f"{c.get('first_name', '')} {c.get('last_name', '')} ({str(c.get('id', ''))[:8]})"
        for c in candidates
    ]
    sel_label = st.selectbox("Candidate", labels, key="gap_cand_select")
    sel_idx = labels.index(sel_label)
    sel_id = str(candidates[sel_idx].get("id", ""))

    # Preview candidate skills
    skills = candidates[sel_idx].get("skills", []) or []
    skill_names = [
        s.get("name", str(s)) if isinstance(s, dict) else str(s)
        for s in skills[:12]
    ]
    if skill_names:
        st.markdown("**Candidate's Skills:**")
        st.markdown("".join(skill_badge(n) for n in skill_names), unsafe_allow_html=True)
    else:
        st.caption("No skills extracted yet. Run skill extraction first.")

with col_right:
    st.markdown("#### 📋 Target Job Description")
    jd_text = st.text_area(
        "Paste the job description",
        height=220,
        placeholder="We need a Full Stack Developer with React, Node.js, TypeScript, PostgreSQL, Docker, Kubernetes, AWS and CI/CD experience...",
        key="gap_jd_input",
    )

st.markdown("<br>", unsafe_allow_html=True)
analyze_btn = st.button("🔬 Analyze Skill Gap", key="btn_analyze_gap")

if analyze_btn:
    if not jd_text.strip():
        st.warning("Please enter a job description.")
    else:
        with st.spinner("Running skill gap analysis…"):
            result = analyze_gap(sel_id, jd_text)

        if result:
            st.markdown("---")
            st.markdown("## 📊 Skill Gap Analysis Results")

            # ── Summary metrics ────────────────────────────────────────────
            existing = result.get("existing_skills", [])
            missing = result.get("missing_skills", [])
            courses = result.get("recommended_courses", [])
            roadmap = result.get("learning_roadmap", [])

            total = len(existing) + len(missing)
            coverage_pct = (len(existing) / total * 100) if total > 0 else 0

            m1, m2, m3, m4 = st.columns(4)
            m1.metric("✅ Skills You Have", len(existing))
            m2.metric("❌ Skills Missing", len(missing))
            m3.metric("📚 Courses Recommended", len(courses))
            m4.metric("🗺️ Coverage", f"{coverage_pct:.0f}%")

            # ── Coverage donut chart ───────────────────────────────────────
            st.markdown("---")
            chart_col, details_col = st.columns([1, 1.5])

            with chart_col:
                st.markdown("#### 🍩 Skill Coverage")
                fig_donut = go.Figure(data=[go.Pie(
                    labels=["Existing Skills", "Missing Skills"],
                    values=[len(existing), max(len(missing), 1)],
                    hole=0.6,
                    marker_colors=["#10b981", "#ef4444"],
                    textinfo="label+percent",
                    hovertemplate="%{label}: %{value}<extra></extra>",
                )])
                fig_donut.update_layout(
                    paper_bgcolor="rgba(0,0,0,0)",
                    font_color="#e6edf3",
                    showlegend=False,
                    margin=dict(l=0, r=0, t=20, b=20),
                    annotations=[dict(
                        text=f"{coverage_pct:.0f}%",
                        x=0.5, y=0.5, font_size=28, font_color="#10b981",
                        showarrow=False, font=dict(weight=700),
                    )],
                )
                st.plotly_chart(fig_donut, use_container_width=True)

            with details_col:
                # Existing vs Missing split view
                e_col, m_col = st.columns(2)
                with e_col:
                    st.markdown("#### ✅ Existing Skills")
                    if existing:
                        st.markdown(
                            "".join(skill_badge(s if isinstance(s, str) else s.get("name", str(s)), "#10b981") for s in existing),
                            unsafe_allow_html=True,
                        )
                    else:
                        st.caption("None matched.")

                with m_col:
                    st.markdown("#### ❌ Missing Skills")
                    if missing:
                        st.markdown(
                            "".join(skill_badge(s if isinstance(s, str) else s.get("name", str(s)), "#ef4444") for s in missing),
                            unsafe_allow_html=True,
                        )
                    else:
                        st.success("No skill gaps! Perfect match.")

            # ── Recommended courses ────────────────────────────────────────
            if courses:
                st.markdown("---")
                st.markdown("#### 📚 Recommended Courses")
                course_cols = st.columns(min(len(courses), 3))
                for i, course in enumerate(courses):
                    col = course_cols[i % len(course_cols)]
                    with col:
                        name = course.get("name", str(course)) if isinstance(course, dict) else str(course)
                        provider = course.get("provider", "") if isinstance(course, dict) else ""
                        url = course.get("url", "") if isinstance(course, dict) else ""
                        duration = course.get("duration", "") if isinstance(course, dict) else ""
                        level = course.get("level", "Beginner") if isinstance(course, dict) else "Beginner"

                        level_color = {"Beginner": "#10b981", "Intermediate": "#f59e0b", "Advanced": "#ef4444"}.get(level, "#8b949e")
                        st.markdown(
                            f"""
                            <div style="background:#1c2128; border:1px solid #30363d;
                                 border-radius:12px; padding:1.2rem; margin-bottom:0.5rem;">
                              <div style="font-weight:700; margin-bottom:0.4rem;">📖 {name}</div>
                              {"<div style='color:#8b949e; font-size:0.82rem;'>" + provider + "</div>" if provider else ""}
                              {"<div style='color:#8b949e; font-size:0.82rem;'>⏱️ " + duration + "</div>" if duration else ""}
                              <span style="background:{level_color}22; color:{level_color};
                                   border:1px solid {level_color}44; border-radius:20px;
                                   padding:2px 8px; font-size:0.75rem; font-weight:600;">
                                {level}
                              </span>
                              {"<br><a href='" + url + "' target='_blank' style='color:#7c3aed; font-size:0.82rem;'>🔗 View Course</a>" if url else ""}
                            </div>
                            """,
                            unsafe_allow_html=True,
                        )

            # ── Learning roadmap ───────────────────────────────────────────
            if roadmap:
                st.markdown("---")
                st.markdown("#### 🗺️ Learning Roadmap")
                for i, step in enumerate(roadmap, 1):
                    step_text = step.get("step", str(step)) if isinstance(step, dict) else str(step)
                    duration_text = step.get("duration", "") if isinstance(step, dict) else ""
                    skills_text = step.get("skills", []) if isinstance(step, dict) else []

                    connector_color = "#7c3aed" if i == 1 else "#30363d"
                    st.markdown(
                        f"""
                        <div style="display:flex; gap:1rem; margin-bottom:1rem; align-items:flex-start;">
                          <div style="
                              min-width:36px; height:36px;
                              background:linear-gradient(135deg,#7c3aed,#a855f7);
                              border-radius:50%; display:flex; align-items:center;
                              justify-content:center; font-weight:800; font-size:0.9rem;
                              flex-shrink:0;
                          ">{i}</div>
                          <div style="background:#1c2128; border:1px solid #30363d;
                               border-radius:10px; padding:1rem; flex:1;">
                            <div style="font-weight:600; margin-bottom:0.3rem;">{step_text}</div>
                            {"<div style='color:#8b949e; font-size:0.82rem;'>⏱️ " + duration_text + "</div>" if duration_text else ""}
                            {"<div style='margin-top:0.4rem;'>" + "".join(skill_badge(s) for s in skills_text) + "</div>" if skills_text else ""}
                          </div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

            with st.expander("📋 Raw API Response", expanded=False):
                st.json(result)
        else:
            st.error("Analysis failed. Please check backend connection and ensure the resume has been parsed.")

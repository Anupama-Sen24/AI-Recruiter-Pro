"""
Page 7 – AI Mock Interview Manager
Start, manage, and review AI mock interviews (LangGraph + Llama 3).
"""
import streamlit as st
import pandas as pd
from utils.ui import apply_theme, page_header, auth_guard, sidebar_branding, status_pill
from utils.api import list_candidates, list_interviews, start_interview, get_interview

st.set_page_config(page_title="AI Mock Interview | AI Recruiter Pro", page_icon="🎤", layout="wide")
apply_theme()
auth_guard()
sidebar_branding()

page_header(
    "🎤", "AI Mock Interview Manager",
    "LangGraph · Llama 3 · Resume-Aware · Dynamic Follow-Ups · Interview Scoring"
)

# ── Mode tabs ────────────────────────────────────────────────────────────────
tab_start, tab_history, tab_guide = st.tabs(["🚀 Start Interview", "📋 Interview History", "📖 How It Works"])

# ── Tab 1: Start Interview ────────────────────────────────────────────────────
with tab_start:
    st.markdown("### Configure New Interview Session")

    with st.spinner("Loading candidates…"):
        candidates = list_candidates(limit=200)

    if not candidates:
        st.warning("No candidates found. Please upload resumes first.")
    else:
        c1, c2 = st.columns(2)
        with c1:
            labels = [
                f"{c.get('first_name','')} {c.get('last_name','')} ({str(c.get('id',''))[:8]})"
                for c in candidates
            ]
            sel_label = st.selectbox("👤 Candidate", labels, key="interview_cand_select")
            sel_idx = labels.index(sel_label)
            sel_id = str(candidates[sel_idx].get("id", ""))

            interview_mode = st.selectbox(
                "🎭 Interview Mode",
                ["HR Interview", "Technical Interview", "System Design Interview", "FAANG Style Interview"],
                key="interview_mode_select",
            )

        with c2:
            difficulty = st.select_slider(
                "⚡ Difficulty Level",
                options=["Entry Level", "Mid Level", "Senior Level", "Staff/Principal", "FAANG"],
                value="Senior Level",
                key="interview_difficulty",
            )
            jd_text = st.text_area(
                "📋 Job Description (optional but recommended)",
                height=120,
                placeholder="Paste the target job description to make the interview role-specific...",
                key="interview_jd",
            )

        difficulty_map = {
            "Entry Level": "easy",
            "Mid Level": "medium",
            "Senior Level": "hard",
            "Staff/Principal": "expert",
            "FAANG": "faang",
        }
        mode_map = {
            "HR Interview": "hr",
            "Technical Interview": "technical",
            "System Design Interview": "system_design",
            "FAANG Style Interview": "faang",
        }

        st.markdown("<br>", unsafe_allow_html=True)
        col_btn, col_info = st.columns([1, 2])
        with col_btn:
            start_btn = st.button("🚀 Start Interview Session", key="btn_start_interview", use_container_width=True)
        with col_info:
            st.markdown(
                f"""
                <div style="background:#1c2128; border:1px solid #30363d;
                     border-radius:10px; padding:0.8rem 1.2rem;">
                  <b>Mode:</b> {interview_mode} &nbsp;|&nbsp;
                  <b>Difficulty:</b> {difficulty} &nbsp;|&nbsp;
                  <b>WebSocket:</b> <code>ws://localhost:8000/api/v1/interviews/ws/{{id}}</code>
                </div>
                """,
                unsafe_allow_html=True,
            )

        if start_btn:
            with st.spinner("Initializing interview session…"):
                result = start_interview(
                    resume_id=sel_id,
                    job_description=jd_text or "",
                    mode=mode_map[interview_mode],
                    difficulty=difficulty_map[difficulty],
                )

            if result:
                interview_id = result.get("interview_id", result.get("id", ""))
                st.session_state["active_interview_id"] = interview_id
                st.success(f"✅ Interview session started! ID: `{interview_id}`")

                st.markdown(
                    f"""
                    <div style="background:#10b98115; border:1px solid #10b98144;
                         border-radius:12px; padding:1.5rem; margin-top:1rem;">
                      <h4 style="margin:0 0 0.5rem; color:#10b981;">🎉 Session Ready</h4>
                      <p style="margin:0 0 0.3rem;">
                        <b>Interview ID:</b> <code>{interview_id}</code>
                      </p>
                      <p style="margin:0; color:#8b949e; font-size:0.9rem;">
                        Connect via WebSocket at:<br>
                        <code>ws://localhost:8000/api/v1/interviews/ws/{interview_id}</code>
                      </p>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

                with st.expander("📋 Full Session Data"):
                    st.json(result)
            else:
                st.error("Failed to start interview. Ensure backend and Ollama are running.")

        # ── Active session inspector ───────────────────────────────────────
        active_id = st.session_state.get("active_interview_id")
        if active_id:
            st.markdown("---")
            st.markdown(f"#### 🔍 Inspect Active Session: `{active_id[:16]}…`")

            if st.button("🔄 Load Session State", key="btn_load_session"):
                with st.spinner("Fetching session…"):
                    session = get_interview(active_id)
                if session:
                    st.session_state["interview_session"] = session

            session = st.session_state.get("interview_session")
            if session:
                s = session
                col_s1, col_s2, col_s3, col_s4 = st.columns(4)
                col_s1.metric("Mode", s.get("mode", "—").title())
                col_s2.metric("Difficulty", s.get("difficulty", "—").title())
                col_s3.metric("Status", s.get("status", "—").title())
                col_s4.metric("Score", f"{s.get('final_score', '—')}")

                # Q&A history
                qa = s.get("questions", s.get("qa_history", []))
                if qa:
                    st.markdown("#### 💬 Q&A Transcript")
                    for i, item in enumerate(qa, 1):
                        q_text = item.get("question", str(item))
                        a_text = item.get("answer", "")
                        q_score = item.get("score")
                        with st.container():
                            st.markdown(
                                f"""
                                <div style="background:#1c2128; border:1px solid #30363d;
                                     border-radius:10px; padding:1rem; margin-bottom:0.5rem;">
                                  <div style="color:#8b949e; font-size:0.78rem; margin-bottom:0.4rem;">
                                    Q{i} {"· Score: " + str(q_score) if q_score is not None else ""}
                                  </div>
                                  <div style="font-weight:600; margin-bottom:0.5rem;">❓ {q_text}</div>
                                  {"<div style='color:#a855f7;'>💬 " + a_text + "</div>" if a_text else "<div style='color:#8b949e; font-style:italic;'>Awaiting answer…</div>"}
                                </div>
                                """,
                                unsafe_allow_html=True,
                            )

# ── Tab 2: Interview History ─────────────────────────────────────────────────
with tab_history:
    st.markdown("### 📋 All Interview Sessions")
    col_r, _ = st.columns([1, 4])
    with col_r:
        refresh_hist = st.button("🔄 Refresh", key="btn_refresh_interviews")

    with st.spinner("Loading interview history…"):
        interviews = list_interviews()

    if interviews:
        rows = []
        for iv in interviews:
            score = iv.get("final_score")
            rows.append({
                "ID": str(iv.get("id", ""))[:12] + "…",
                "Candidate": str(iv.get("resume_id", "N/A"))[:10] + "…",
                "Mode": iv.get("mode", "—").replace("_", " ").title(),
                "Difficulty": iv.get("difficulty", "—").title(),
                "Status": iv.get("status", "—").title(),
                "Score": f"{score:.1f}" if score is not None else "—",
                "Started": str(iv.get("created_at", ""))[:19].replace("T", " "),
            })
        df = pd.DataFrame(rows)
        st.dataframe(df, use_container_width=True, hide_index=True)

        # Stats
        st.markdown("#### 📊 Session Statistics")
        stat1, stat2, stat3 = st.columns(3)
        stat1.metric("Total Sessions", len(interviews))
        completed = [iv for iv in interviews if iv.get("status") == "completed"]
        stat2.metric("Completed", len(completed))
        scores = [iv.get("final_score", 0) for iv in completed if iv.get("final_score")]
        avg_score = sum(scores) / len(scores) if scores else 0
        stat3.metric("Avg Score", f"{avg_score:.1f}")
    else:
        st.info("No interviews yet. Start your first session in the **Start Interview** tab.")

# ── Tab 3: How It Works ───────────────────────────────────────────────────────
with tab_guide:
    st.markdown(
        """
        ### 🏗️ System Architecture

        The AI Mock Interview Agent is built on **LangGraph** + **Llama 3** (via Ollama).

        #### 🔄 Interview Flow
        1. **Context Loading** — Resume data and job description are loaded into the agent context
        2. **Opening Question** — LLM generates a role-appropriate opening question
        3. **Answer Evaluation** — Each answer is scored and stored
        4. **Follow-Up Generation** — LangGraph dynamically decides next question based on previous answers
        5. **Scoring** — Final weighted score computed across all dimensions
        6. **Feedback** — Comprehensive feedback report generated

        #### 🎭 Interview Modes
        | Mode | Focus |
        |------|-------|
        | **HR Interview** | Culture fit, motivation, soft skills |
        | **Technical Interview** | Coding, algorithms, system knowledge |
        | **System Design** | Architecture, scalability, trade-offs |
        | **FAANG Style** | Behavioral (STAR) + Technical + System Design |

        #### ⚡ WebSocket Integration
        Connect to the real-time interview via:
        ```
        ws://localhost:8000/api/v1/interviews/ws/{interview_id}
        ```
        Send JSON messages: `{"message": "Your answer here"}`
        Receive: `{"question": "...", "score": 85, "feedback": "..."}`

        #### 🎙️ Voice Mode
        For real-time voice interviews, use **Page 8 – Voice Interview** which integrates
        Whisper (STT) and Coqui TTS through WebRTC.
        """
    )

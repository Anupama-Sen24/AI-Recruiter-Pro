"""
Page 8 – Recruiter Copilot (RAG)
AI-powered conversational search over the candidate database.
Uses LangChain · FAISS · Llama 3 · Conversational Memory.
"""
import streamlit as st
import uuid
from utils.ui import apply_theme, page_header, auth_guard, sidebar_branding
from utils.api import chat_copilot, get_copilot_history

st.set_page_config(page_title="Recruiter Copilot | AI Recruiter Pro", page_icon="🤖", layout="wide")
apply_theme()
auth_guard()
sidebar_branding()

page_header(
    "🤖", "Recruiter Copilot",
    "Semantic candidate search · LangChain RAG · FAISS · Llama 3 · Conversational Memory"
)

# ── Session init ──────────────────────────────────────────────────────────────
if "copilot_session_id" not in st.session_state:
    st.session_state["copilot_session_id"] = str(uuid.uuid4())

if "messages" not in st.session_state:
    st.session_state["messages"] = []

session_id = st.session_state["copilot_session_id"]

# ── Sidebar controls ──────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("---")
    st.markdown("### 🤖 Copilot Settings")
    st.markdown(
        f"""
        <div style="background:#1c2128; border:1px solid #30363d;
             border-radius:10px; padding:0.8rem;">
          <div style="font-size:0.78rem; color:#8b949e;">Session ID</div>
          <code style="font-size:0.72rem;">{session_id[:20]}…</code>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if st.button("🔄 New Session", key="btn_new_session"):
        st.session_state["copilot_session_id"] = str(uuid.uuid4())
        st.session_state["messages"] = []
        st.rerun()

    if st.button("📖 Load History", key="btn_load_history"):
        with st.spinner("Loading history…"):
            history = get_copilot_history(session_id)
        if history:
            st.session_state["messages"] = []
            for h in history:
                st.session_state["messages"].append({
                    "role": h.get("role", "user"),
                    "content": h.get("content", ""),
                    "sources": h.get("sources", []),
                })
            st.rerun()

    st.markdown("---")
    st.markdown("#### 💡 Example Queries")
    example_queries = [
        "Show Python candidates",
        "Find SQL experts with 3+ years",
        "Best match for Data Scientist role",
        "Candidates with AWS and Docker",
        "Top React developers",
        "Who has machine learning experience?",
        "Find candidates with FastAPI skills",
        "Show candidates from 2024",
    ]
    for q in example_queries:
        if st.button(f"→ {q}", key=f"ex_{q[:20]}", use_container_width=True):
            # Inject as user message
            st.session_state["_pending_query"] = q
            st.rerun()

# ── Main chat layout ──────────────────────────────────────────────────────────
col_chat, col_info = st.columns([2.5, 1])

with col_chat:
    # ── Message history ────────────────────────────────────────────────────
    chat_container = st.container(height=480)
    with chat_container:
        if not st.session_state["messages"]:
            st.markdown(
                """
                <div style="text-align:center; padding: 3rem 1rem; color:#8b949e;">
                  <div style="font-size:3rem; margin-bottom:1rem;">🤖</div>
                  <h3 style="color:#e6edf3; margin-bottom:0.5rem;">Ask me anything about your candidates</h3>
                  <p style="max-width:400px; margin:0 auto;">
                    I have semantic access to your entire candidate database.
                    Try <em>"Show Python candidates"</em> or
                    <em>"Find best match for Data Scientist"</em>
                  </p>
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            for msg in st.session_state["messages"]:
                with st.chat_message(msg["role"], avatar="🧑‍💼" if msg["role"] == "user" else "🤖"):
                    st.markdown(msg["content"])
                    sources = msg.get("sources", [])
                    if sources:
                        with st.expander(f"📎 {len(sources)} Source(s)", expanded=False):
                            for src in sources:
                                if isinstance(src, dict):
                                    cid = src.get("candidate_id", "")
                                    score = src.get("relevance_score", "")
                                    excerpt = src.get("excerpt", str(src))
                                    relevance_pct = f"{float(score) * 100:.0f}%" if score else "—"
                                    st.markdown(
                                        f"""
                                        <div style="background:#1c2128; border:1px solid #30363d;
                                             border-radius:8px; padding:0.8rem; margin-bottom:0.4rem;
                                             font-size:0.83rem;">
                                          <div style="color:#8b949e; margin-bottom:0.3rem;">
                                            <b>ID:</b> <code>{str(cid)[:20]}</code>
                                            &nbsp;·&nbsp; <b>Relevance:</b> {relevance_pct}
                                          </div>
                                          <div>{excerpt[:200]}…</div>
                                        </div>
                                        """,
                                        unsafe_allow_html=True,
                                    )
                                else:
                                    st.write(src)

    # ── Handle pending query from sidebar ─────────────────────────────────
    pending = st.session_state.pop("_pending_query", None)

    # ── Chat input ─────────────────────────────────────────────────────────
    prompt = st.chat_input(
        "Ask about candidates (e.g., 'Find Python developers with 5+ years experience')",
        key="copilot_chat_input",
    )

    if pending:
        prompt = pending

    if prompt:
        # Add user message
        st.session_state["messages"].append({"role": "user", "content": prompt, "sources": []})

        # Get AI response
        with st.spinner("🔍 Searching candidate database…"):
            response = chat_copilot(session_id, prompt)

        if response:
            reply = response.get("reply", response.get("answer", ""))
            sources = response.get("sources", [])
            st.session_state["messages"].append({
                "role": "assistant",
                "content": reply,
                "sources": sources,
            })
        else:
            st.session_state["messages"].append({
                "role": "assistant",
                "content": "⚠️ The Copilot is currently unavailable. Please ensure Ollama and the backend are running.",
                "sources": [],
            })

        st.rerun()

# ── Info panel ────────────────────────────────────────────────────────────────
with col_info:
    st.markdown(
        """
        <div style="background:#1c2128; border:1px solid #30363d;
             border-radius:14px; padding:1.5rem; margin-bottom:1rem;">
          <h4 style="margin:0 0 1rem; color:#a855f7;">🏗️ RAG Architecture</h4>
          <div style="font-size:0.85rem; color:#8b949e; line-height:1.7;">
            <div style="margin-bottom:0.5rem;">
              <span style="color:#e6edf3; font-weight:600;">1. Vector Store</span><br>
              FAISS index over candidate profiles (skills, experience, summary)
            </div>
            <div style="margin-bottom:0.5rem;">
              <span style="color:#e6edf3; font-weight:600;">2. Retrieval</span><br>
              Top-k semantic nearest neighbors via cosine similarity
            </div>
            <div style="margin-bottom:0.5rem;">
              <span style="color:#e6edf3; font-weight:600;">3. Generation</span><br>
              Llama 3 synthesizes answer from retrieved context
            </div>
            <div>
              <span style="color:#e6edf3; font-weight:600;">4. Memory</span><br>
              Conversational context persisted in PostgreSQL
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Stats
    msg_count = len(st.session_state["messages"])
    user_msgs = sum(1 for m in st.session_state["messages"] if m["role"] == "user")
    st.markdown(
        f"""
        <div style="background:#1c2128; border:1px solid #30363d;
             border-radius:14px; padding:1.2rem;">
          <h4 style="margin:0 0 0.8rem;">📊 Session Stats</h4>
          <div style="display:flex; justify-content:space-between; margin-bottom:0.4rem;">
            <span style="color:#8b949e;">Messages</span>
            <span style="font-weight:600;">{msg_count}</span>
          </div>
          <div style="display:flex; justify-content:space-between; margin-bottom:0.4rem;">
            <span style="color:#8b949e;">Your queries</span>
            <span style="font-weight:600;">{user_msgs}</span>
          </div>
          <div style="display:flex; justify-content:space-between;">
            <span style="color:#8b949e;">AI responses</span>
            <span style="font-weight:600;">{msg_count - user_msgs}</span>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Clear chat
    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("🗑️ Clear Chat", key="btn_clear_chat", use_container_width=True):
        st.session_state["messages"] = []
        st.rerun()

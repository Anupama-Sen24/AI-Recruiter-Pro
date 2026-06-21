"""
AI Recruiter Pro – Enterprise Dashboard
Main entry point (Login page).
"""
import streamlit as st
from utils.api import login, register
from utils.ui import apply_theme, THEME_CSS

# ── Page config (MUST be first Streamlit call) ─────────────────────────────
st.set_page_config(
    page_title="AI Recruiter Pro | Login",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="collapsed",
)

apply_theme()

# ── Session defaults ────────────────────────────────────────────────────────
if "token" not in st.session_state:
    st.session_state["token"] = None
if "user_email" not in st.session_state:
    st.session_state["user_email"] = ""

# ── Already logged in → redirect hint ──────────────────────────────────────
if st.session_state["token"]:
    st.markdown(
        """
        <div style="text-align:center; padding: 4rem 2rem;">
          <div style="font-size:4rem; margin-bottom:1rem;">✅</div>
          <h2>You are logged in!</h2>
          <p style="color:#8b949e;">Use the <b>sidebar</b> to navigate between modules.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    col1, col2, col3 = st.columns([1, 1, 1])
    with col2:
        if st.button("🚪 Logout", use_container_width=True):
            st.session_state["token"] = None
            st.session_state["user_email"] = ""
            st.rerun()
    st.stop()

# ── Hero section ────────────────────────────────────────────────────────────
st.markdown(
    """
    <div style="
        text-align: center;
        padding: 3.5rem 2rem 2rem;
    ">
      <div style="
          display: inline-flex; align-items: center; gap: 0.5rem;
          background: rgba(124,58,237,0.15);
          border: 1px solid rgba(124,58,237,0.3);
          border-radius: 50px; padding: 0.4rem 1.2rem;
          margin-bottom: 1.5rem;
          font-size: 0.85rem; color: #a855f7; font-weight: 600;
      ">
        🚀 Powered by LangChain · FAISS · Llama 3 · Whisper
      </div>
      <h1 style="
          font-size: 3.2rem; font-weight: 800;
          background: linear-gradient(135deg, #e6edf3 30%, #a855f7 100%);
          -webkit-background-clip: text; -webkit-text-fill-color: transparent;
          line-height: 1.15; margin-bottom: 0.75rem;
      ">
        AI Recruiter Pro
      </h1>
      <p style="color:#8b949e; font-size:1.1rem; max-width:520px; margin:0 auto 2.5rem;">
        Enterprise-grade AI recruiting platform.<br>
        Semantic Matching · Skill Gap Analysis · AI Mock Interviews
      </p>
    </div>
    """,
    unsafe_allow_html=True,
)

# ── Login card ──────────────────────────────────────────────────────────────
col1, col_form, col3 = st.columns([1, 1.2, 1])
with col_form:
    st.markdown(
        """
        <div style="
            background: #1c2128;
            border: 1px solid #30363d;
            border-radius: 18px;
            padding: 2.5rem;
            box-shadow: 0 8px 40px rgba(0,0,0,0.5);
        ">
        """,
        unsafe_allow_html=True,
    )

    tab_login, tab_register = st.tabs(["🔑 Sign In", "📝 Create Account"])

    # ── Sign In tab ──────────────────────────────────────────────────────
    with tab_login:
        st.markdown("<br>", unsafe_allow_html=True)
        email = st.text_input("Email Address", placeholder="recruiter@company.com", key="login_email")
        password = st.text_input("Password", type="password", placeholder="••••••••", key="login_pwd")
        st.markdown("<br>", unsafe_allow_html=True)

        if st.button("Sign In →", use_container_width=True, key="btn_login"):
            if not email or not password:
                st.error("Please fill in both fields.")
            else:
                with st.spinner("Authenticating..."):
                    token = login(email, password)
                if token:
                    st.session_state["token"] = token
                    st.session_state["user_email"] = email
                    st.success("Welcome back! Redirecting...")
                    st.balloons()
                    st.rerun()
                else:
                    st.error("Invalid credentials. Please check your email and password.")

        st.markdown(
            """
            <div style="text-align:center; margin-top:1rem; color:#8b949e; font-size:0.82rem;">
              Demo: <code>admin@example.com</code> / <code>admin123</code>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # ── Register tab ─────────────────────────────────────────────────────
    with tab_register:
        st.markdown("<br>", unsafe_allow_html=True)
        r_name = st.text_input("Full Name", placeholder="Jane Recruiter", key="reg_name")
        r_email = st.text_input("Email Address", placeholder="jane@company.com", key="reg_email")
        r_pwd = st.text_input("Password", type="password", placeholder="Min 8 characters", key="reg_pwd")
        r_pwd2 = st.text_input("Confirm Password", type="password", placeholder="Repeat password", key="reg_pwd2")
        st.markdown("<br>", unsafe_allow_html=True)

        if st.button("Create Account →", use_container_width=True, key="btn_register"):
            if not all([r_name, r_email, r_pwd, r_pwd2]):
                st.error("Please fill in all fields.")
            elif r_pwd != r_pwd2:
                st.error("Passwords do not match.")
            elif len(r_pwd) < 8:
                st.error("Password must be at least 8 characters.")
            else:
                with st.spinner("Creating your account..."):
                    result = register(r_email, r_pwd, r_name)
                if result:
                    st.success("Account created! Please sign in.")
                else:
                    st.error("Registration failed. Email may already exist.")

    st.markdown("</div>", unsafe_allow_html=True)

# ── Feature pills ────────────────────────────────────────────────────────────
st.markdown("<br><br>", unsafe_allow_html=True)

features = [
    ("🧠", "Semantic Matching", "all-MiniLM-L6-v2 embeddings"),
    ("📊", "Candidate Ranking", "35% Skills · 25% Experience"),
    ("🔍", "Skill Gap Analysis", "Courses + Roadmap"),
    ("💬", "AI Mock Interview", "LangGraph + Llama 3"),
    ("🎙️", "Voice Interview", "Whisper + Coqui TTS"),
    ("🤖", "Recruiter Copilot", "RAG · FAISS · LangChain"),
]

cols = st.columns(len(features))
for col, (icon, title, sub) in zip(cols, features):
    with col:
        st.markdown(
            f"""
            <div style="
                background:#1c2128; border:1px solid #30363d;
                border-radius:12px; padding:1.2rem; text-align:center;
                transition: border-color 0.2s;
            ">
              <div style="font-size:1.8rem;">{icon}</div>
              <div style="font-weight:700; font-size:0.9rem; margin:0.4rem 0 0.2rem;">{title}</div>
              <div style="color:#8b949e; font-size:0.75rem;">{sub}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

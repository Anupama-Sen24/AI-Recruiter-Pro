"""
Shared UI helpers: CSS injection, card components, metric badges.
Import this in every page with:  from utils.ui import apply_theme, card, metric_card
"""
import streamlit as st


# ─── Master CSS ──────────────────────────────────────────────────────────────

THEME_CSS = """
<style>
/* ── Google Font ── */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

/* ── Root variables ── */
:root {
  --bg-primary:    #0d1117;
  --bg-secondary:  #161b22;
  --bg-card:       #1c2128;
  --bg-card-hover: #21262d;
  --accent:        #7c3aed;
  --accent-light:  #a855f7;
  --accent-glow:   rgba(124, 58, 237, 0.25);
  --green:         #10b981;
  --amber:         #f59e0b;
  --red:           #ef4444;
  --blue:          #3b82f6;
  --text-primary:  #e6edf3;
  --text-muted:    #8b949e;
  --border:        #30363d;
  --radius:        12px;
  --radius-lg:     18px;
  --shadow:        0 4px 24px rgba(0,0,0,0.45);
}

/* ── Global reset ── */
html, body, [class*="css"] {
  font-family: 'Inter', sans-serif !important;
  background-color: var(--bg-primary) !important;
  color: var(--text-primary) !important;
}

/* ── Sidebar ── */
section[data-testid="stSidebar"] {
  background: var(--bg-secondary) !important;
  border-right: 1px solid var(--border) !important;
}
section[data-testid="stSidebar"] * { color: var(--text-primary) !important; }
section[data-testid="stSidebar"] .stRadio label { font-weight: 500; }

/* ── Main container ── */
.main .block-container {
  padding: 2rem 2.5rem !important;
  max-width: 1400px !important;
}

/* ── Headings ── */
h1 { font-size: 2rem !important; font-weight: 800 !important; letter-spacing: -0.5px; }
h2 { font-size: 1.5rem !important; font-weight: 700 !important; }
h3 { font-size: 1.15rem !important; font-weight: 600 !important; }

/* ── Buttons ── */
.stButton > button {
  background: linear-gradient(135deg, var(--accent), var(--accent-light)) !important;
  color: #fff !important;
  border: none !important;
  border-radius: 8px !important;
  font-weight: 600 !important;
  padding: 0.55rem 1.4rem !important;
  transition: all 0.2s ease !important;
  box-shadow: 0 2px 8px var(--accent-glow) !important;
}
.stButton > button:hover {
  transform: translateY(-2px) !important;
  box-shadow: 0 6px 20px var(--accent-glow) !important;
}
.stButton > button:active { transform: translateY(0) !important; }

/* Secondary / outline button helper */
button[data-secondary="true"] {
  background: transparent !important;
  border: 1px solid var(--accent) !important;
  color: var(--accent-light) !important;
}

/* ── Inputs ── */
.stTextInput > div > div > input,
.stTextArea textarea,
.stSelectbox > div > div > div {
  background: var(--bg-card) !important;
  border: 1px solid var(--border) !important;
  border-radius: 8px !important;
  color: var(--text-primary) !important;
}
.stTextInput > div > div > input:focus,
.stTextArea textarea:focus {
  border-color: var(--accent) !important;
  box-shadow: 0 0 0 3px var(--accent-glow) !important;
}

/* ── File uploader ── */
.stFileUploader > div {
  background: var(--bg-card) !important;
  border: 2px dashed var(--border) !important;
  border-radius: var(--radius) !important;
  transition: border-color 0.2s;
}
.stFileUploader > div:hover { border-color: var(--accent) !important; }

/* ── Metric cards ── */
[data-testid="stMetric"] {
  background: var(--bg-card) !important;
  border: 1px solid var(--border) !important;
  border-radius: var(--radius) !important;
  padding: 1.2rem !important;
}
[data-testid="stMetricValue"] { font-size: 2rem !important; font-weight: 700 !important; }
[data-testid="stMetricDelta"] { font-size: 0.85rem !important; }

/* ── Dataframe ── */
.stDataFrame { border-radius: var(--radius) !important; overflow: hidden; }
.stDataFrame thead th {
  background: var(--bg-secondary) !important;
  color: var(--accent-light) !important;
  font-weight: 600 !important;
}
.stDataFrame tbody tr:nth-child(even) { background: var(--bg-card) !important; }
.stDataFrame tbody tr:hover { background: var(--bg-card-hover) !important; }

/* ── Tabs ── */
.stTabs [data-baseweb="tab-list"] {
  background: var(--bg-card) !important;
  border-radius: 10px !important;
  padding: 4px !important;
  gap: 4px !important;
  border-bottom: none !important;
}
.stTabs [data-baseweb="tab"] {
  border-radius: 8px !important;
  color: var(--text-muted) !important;
  font-weight: 500 !important;
  padding: 0.45rem 1.1rem !important;
}
.stTabs [aria-selected="true"] {
  background: linear-gradient(135deg, var(--accent), var(--accent-light)) !important;
  color: #fff !important;
}

/* ── Expander ── */
.streamlit-expanderHeader {
  background: var(--bg-card) !important;
  border-radius: 8px !important;
  font-weight: 600 !important;
}

/* ── Spinner ── */
.stSpinner > div { border-top-color: var(--accent) !important; }

/* ── Progress bar ── */
.stProgress > div > div { background: linear-gradient(90deg, var(--accent), var(--accent-light)) !important; }

/* ── Toast ── */
.stToast { background: var(--bg-card) !important; border: 1px solid var(--border) !important; }

/* ── Chat ── */
[data-testid="stChatMessage"] {
  background: var(--bg-card) !important;
  border: 1px solid var(--border) !important;
  border-radius: var(--radius) !important;
}

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-track { background: var(--bg-primary); }
::-webkit-scrollbar-thumb { background: var(--accent); border-radius: 3px; }

/* ── Slider ── */
.stSlider [data-baseweb="slider"] div[role="slider"] {
  background: var(--accent) !important;
}

/* ── Divider ── */
hr { border-color: var(--border) !important; }

/* ── Alert info/success/warning/error ── */
.stAlert { border-radius: var(--radius) !important; }
</style>
"""

# ─── Inject theme CSS ─────────────────────────────────────────────────────────

def apply_theme():
    """Call once at the top of each page to inject the enterprise theme."""
    st.markdown(THEME_CSS, unsafe_allow_html=True)


# ─── Reusable HTML components ─────────────────────────────────────────────────

def page_header(icon: str, title: str, subtitle: str = ""):
    """Gradient header banner."""
    st.markdown(
        f"""
        <div style="
            background: linear-gradient(135deg, #1c2128 0%, #161b22 60%, #0d1117 100%);
            border: 1px solid #30363d;
            border-radius: 18px;
            padding: 2rem 2.5rem;
            margin-bottom: 2rem;
            position: relative;
            overflow: hidden;
        ">
          <div style="
              position: absolute; top: -40px; right: -40px;
              width: 160px; height: 160px;
              border-radius: 50%;
              background: radial-gradient(circle, rgba(124,58,237,0.25), transparent 70%);
          "></div>
          <h1 style="margin:0; font-size:2rem; font-weight:800;">
            {icon} {title}
          </h1>
          {"<p style='margin:0.4rem 0 0; color:#8b949e; font-size:0.95rem;'>" + subtitle + "</p>" if subtitle else ""}
        </div>
        """,
        unsafe_allow_html=True,
    )


def card(content_html: str, padding: str = "1.5rem"):
    """Glassmorphism card wrapper."""
    st.markdown(
        f"""
        <div style="
            background: #1c2128;
            border: 1px solid #30363d;
            border-radius: 14px;
            padding: {padding};
            margin-bottom: 1rem;
        ">
          {content_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def skill_badge(skill: str, color: str = "#7c3aed"):
    return (
        f'<span style="background:{color}22; color:{color}; border:1px solid {color}44;'
        f' border-radius:20px; padding:3px 12px; font-size:0.8rem; font-weight:600;'
        f' margin:2px; display:inline-block;">{skill}</span>'
    )


def score_gauge_html(score: float, label: str = "Match Score") -> str:
    """Returns an SVG-based circular gauge HTML string."""
    pct = max(0, min(100, score))
    # Color interpolation
    if pct >= 75:
        color = "#10b981"
    elif pct >= 50:
        color = "#f59e0b"
    else:
        color = "#ef4444"
    circumference = 2 * 3.14159 * 45
    dash = circumference * pct / 100
    gap = circumference - dash
    return f"""
    <div style="text-align:center; padding: 1rem;">
      <svg width="120" height="120" viewBox="0 0 120 120">
        <circle cx="60" cy="60" r="45" fill="none" stroke="#30363d" stroke-width="10"/>
        <circle cx="60" cy="60" r="45" fill="none" stroke="{color}" stroke-width="10"
          stroke-dasharray="{dash:.1f} {gap:.1f}"
          stroke-dashoffset="{circumference * 0.25:.1f}"
          stroke-linecap="round"/>
        <text x="60" y="55" text-anchor="middle" fill="{color}" font-size="22" font-weight="700"
              font-family="Inter,sans-serif">{pct:.0f}</text>
        <text x="60" y="73" text-anchor="middle" fill="#8b949e" font-size="11"
              font-family="Inter,sans-serif">%</text>
      </svg>
      <p style="margin:0; color:#8b949e; font-size:0.85rem; font-weight:500;">{label}</p>
    </div>
    """


def status_pill(text: str, status: str = "default") -> str:
    """status: 'success' | 'warning' | 'error' | 'info' | 'default'"""
    colors = {
        "success": ("#10b981", "#10b98120"),
        "warning": ("#f59e0b", "#f59e0b20"),
        "error":   ("#ef4444", "#ef444420"),
        "info":    ("#3b82f6", "#3b82f620"),
        "default": ("#8b949e", "#8b949e20"),
    }
    fg, bg = colors.get(status, colors["default"])
    return (
        f'<span style="background:{bg}; color:{fg}; border:1px solid {fg}44;'
        f' border-radius:20px; padding:3px 10px; font-size:0.78rem; font-weight:600;">'
        f'{text}</span>'
    )


def auth_guard():
    """Redirect to login if not authenticated."""
    if not st.session_state.get("token"):
        st.markdown(
            """
            <div style="text-align:center; padding: 5rem 2rem;">
              <div style="font-size:4rem;">🔐</div>
              <h2 style="color:#e6edf3; margin:1rem 0 0.5rem;">Authentication Required</h2>
              <p style="color:#8b949e;">Please go to the <b>Home</b> page and log in to continue.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.stop()


def sidebar_branding():
    """Inject brand logo + info into sidebar."""
    st.sidebar.markdown(
        """
        <div style="
            background: linear-gradient(135deg, #7c3aed22, #a855f722);
            border: 1px solid #7c3aed44;
            border-radius: 12px;
            padding: 1rem;
            margin-bottom: 1rem;
            text-align: center;
        ">
          <div style="font-size:2rem;">🤖</div>
          <div style="font-weight:700; font-size:1rem; color:#a855f7;">AI Recruiter Pro</div>
          <div style="font-size:0.75rem; color:#8b949e;">Enterprise Edition v1.0</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

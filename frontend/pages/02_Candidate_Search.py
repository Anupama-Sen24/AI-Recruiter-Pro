"""
Page 2 – Candidate Search
Filter and browse candidates stored in the system.
"""
import streamlit as st
import pandas as pd
from utils.ui import apply_theme, page_header, skill_badge, auth_guard, sidebar_branding, status_pill
from utils.api import list_candidates, get_resume

st.set_page_config(page_title="Candidate Search | AI Recruiter Pro", page_icon="🔍", layout="wide")
apply_theme()
auth_guard()
sidebar_branding()

page_header("🔍", "Candidate Search", "Browse, filter, and inspect candidate profiles from the talent pool")

# ── Filters ──────────────────────────────────────────────────────────────────
st.markdown("### 🎛️ Search Filters")

with st.container():
    c1, c2, c3, c4 = st.columns([2, 2, 1.5, 1])
    with c1:
        search_name = st.text_input("Search by name or email", placeholder="e.g. John, jane@…", key="search_name_input")
    with c2:
        search_skill = st.text_input("Filter by skill", placeholder="e.g. Python, AWS, React", key="search_skill_input")
    with c3:
        min_exp = st.number_input("Min. Experience (yrs)", min_value=0, max_value=30, value=0, step=1, key="min_exp_input")
    with c4:
        parsed_only = st.checkbox("Parsed only", value=False, key="parsed_only_check")

    st.markdown("<br>", unsafe_allow_html=True)
    search_btn = st.button("🔎 Search Candidates", key="btn_search_candidates")

# ── Load + filter ────────────────────────────────────────────────────────────
@st.cache_data(ttl=30, show_spinner=False)
def load_all_candidates():
    return list_candidates(limit=500)

with st.spinner("Loading talent pool…"):
    all_candidates = load_all_candidates()

# Apply client-side filters
filtered = all_candidates

if search_name:
    q = search_name.lower()
    filtered = [
        c for c in filtered
        if q in str(c.get("first_name", "")).lower()
        or q in str(c.get("last_name", "")).lower()
        or q in str(c.get("email", "")).lower()
    ]

if search_skill:
    q = search_skill.lower()
    def has_skill(c):
        skills = c.get("skills", []) or []
        for s in skills:
            name = s.get("name", "") if isinstance(s, dict) else str(s)
            if q in name.lower():
                return True
        return False
    filtered = [c for c in filtered if has_skill(c)]

if parsed_only:
    filtered = [c for c in filtered if c.get("is_parsed")]

# ── Stats row ────────────────────────────────────────────────────────────────
st.markdown("---")
m1, m2, m3, m4 = st.columns(4)
m1.metric("🗃️ Total Candidates", len(all_candidates))
m2.metric("🔍 Matching Results", len(filtered))
m3.metric("✅ Parsed Resumes", sum(1 for c in all_candidates if c.get("is_parsed")))
m4.metric("🧠 Skills Extracted", sum(1 for c in all_candidates if c.get("skills")))

# ── Results ──────────────────────────────────────────────────────────────────
st.markdown(f"### Results ({len(filtered)} candidates)")

if not filtered:
    st.info("No candidates match your filters. Try broadening your search.")
else:
    # Build dataframe for overview
    rows = []
    for c in filtered:
        skills = c.get("skills", []) or []
        skill_names = [
            s.get("name", str(s)) if isinstance(s, dict) else str(s)
            for s in skills[:6]
        ]
        rows.append({
            "ID": str(c.get("id", ""))[:8] + "…",
            "_full_id": str(c.get("id", "")),
            "Name": f"{c.get('first_name','?')} {c.get('last_name','')}".strip(),
            "Email": c.get("email", "—"),
            "Phone": c.get("phone", "—"),
            "Status": "✅ Parsed" if c.get("is_parsed") else "⏳ Pending",
            "Skills (preview)": ", ".join(skill_names) if skill_names else "—",
        })

    df = pd.DataFrame(rows)
    display_df = df.drop(columns=["_full_id"])
    st.dataframe(display_df, use_container_width=True, hide_index=True)

    # ── Detailed profile view ─────────────────────────────────────────────
    st.markdown("---")
    st.markdown("### 👤 Candidate Profile Viewer")

    candidate_labels = [
        f"{r['Name']} ({r['ID']})" for r in rows
    ]
    selected_label = st.selectbox("Select candidate to inspect:", candidate_labels, key="profile_select")
    sel_idx = candidate_labels.index(selected_label)
    sel_full_id = rows[sel_idx]["_full_id"]
    sel_candidate = filtered[sel_idx]

    if st.button("📋 Load Full Profile", key="btn_load_profile"):
        with st.spinner("Loading profile…"):
            profile = get_resume(sel_full_id)
        if profile:
            st.session_state["selected_profile"] = profile
        else:
            st.session_state["selected_profile"] = sel_candidate

    # Display profile if in session state
    profile_data = st.session_state.get("selected_profile")
    if profile_data and str(profile_data.get("id", "")) == sel_full_id:
        p = profile_data
        col_info, col_skills = st.columns([1, 1])

        with col_info:
            st.markdown(
                f"""
                <div style="background:#1c2128; border:1px solid #30363d; border-radius:14px; padding:1.5rem;">
                  <div style="font-size:2.5rem; text-align:center; margin-bottom:0.5rem;">👤</div>
                  <h3 style="text-align:center; margin:0 0 0.3rem;">
                    {p.get('first_name','')} {p.get('last_name','')}
                  </h3>
                  <p style="text-align:center; color:#8b949e; margin:0 0 1rem;">
                    {p.get('email', '—')}
                  </p>
                  <table style="width:100%; border-collapse:collapse;">
                    <tr><td style="color:#8b949e; padding:0.3rem 0;">📞 Phone</td>
                        <td style="padding:0.3rem 0;">{p.get('phone','—')}</td></tr>
                    <tr><td style="color:#8b949e; padding:0.3rem 0;">📍 Location</td>
                        <td style="padding:0.3rem 0;">{p.get('location','—')}</td></tr>
                    <tr><td style="color:#8b949e; padding:0.3rem 0;">📄 File</td>
                        <td style="padding:0.3rem 0; font-size:0.85rem;">{p.get('filename','—')}</td></tr>
                    <tr><td style="color:#8b949e; padding:0.3rem 0;">✅ Parsed</td>
                        <td style="padding:0.3rem 0;">{"Yes" if p.get('is_parsed') else "No"}</td></tr>
                  </table>
                </div>
                """,
                unsafe_allow_html=True,
            )

        with col_skills:
            skills = p.get("skills", []) or []
            if skills:
                st.markdown(
                    '<div style="background:#1c2128; border:1px solid #30363d; border-radius:14px; padding:1.5rem;">'
                    '<h4 style="margin:0 0 1rem;">🧠 Skills</h4>',
                    unsafe_allow_html=True,
                )
                # Group by category if available
                categories: dict = {}
                for s in skills:
                    if isinstance(s, dict):
                        cat = s.get("category", "General")
                        name = s.get("name", str(s))
                    else:
                        cat, name = "General", str(s)
                    categories.setdefault(cat, []).append(name)

                badge_html = ""
                for cat, names in categories.items():
                    badge_html += f'<div style="margin-bottom:0.7rem;"><span style="color:#8b949e; font-size:0.78rem; font-weight:600; text-transform:uppercase;">{cat}</span><br>'
                    badge_html += "".join(skill_badge(n) for n in names)
                    badge_html += "</div>"
                st.markdown(badge_html + "</div>", unsafe_allow_html=True)

        # Parsed data expander
        parsed = p.get("parsed_data")
        if parsed:
            with st.expander("📊 Full Parsed Data (JSON)", expanded=False):
                st.json(parsed)

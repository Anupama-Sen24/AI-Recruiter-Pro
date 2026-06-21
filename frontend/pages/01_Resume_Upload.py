"""
Page 1 – Resume Upload
Upload PDF/DOCX resumes, trigger parsing + skill extraction pipeline.
"""
import streamlit as st
import pandas as pd
from utils.ui import apply_theme, page_header, card, skill_badge, auth_guard, sidebar_branding
from utils.api import upload_resume, list_resumes, parse_resume, extract_skills

st.set_page_config(page_title="Resume Upload | AI Recruiter Pro", page_icon="📄", layout="wide")
apply_theme()
auth_guard()
sidebar_branding()

page_header("📄", "Resume Upload", "Upload PDF / DOCX resumes and trigger the AI parsing pipeline")

# ── Upload section ───────────────────────────────────────────────────────────
with st.container():
    st.markdown("### Upload Resumes")
    uploaded_files = st.file_uploader(
        "Drag & drop or click to browse",
        type=["pdf", "docx"],
        accept_multiple_files=True,
        label_visibility="collapsed",
    )

    col_a, col_b, col_c = st.columns([1, 1, 3])
    with col_a:
        run_parse = st.checkbox("Auto-parse after upload", value=True)
    with col_b:
        run_skills = st.checkbox("Auto-extract skills", value=True)

    st.markdown("<br>", unsafe_allow_html=True)

    if uploaded_files:
        st.markdown(f"**{len(uploaded_files)} file(s) selected:**")
        for f in uploaded_files:
            size_kb = f.size / 1024
            st.markdown(
                f'<span style="color:#8b949e; font-size:0.85rem;">📎 {f.name} — {size_kb:.1f} KB</span>',
                unsafe_allow_html=True,
            )

    st.markdown("<br>", unsafe_allow_html=True)
    upload_btn = st.button("🚀 Upload & Process", use_container_width=False, key="btn_upload_process")

if upload_btn:
    if not uploaded_files:
        st.warning("Please select at least one file.")
    else:
        progress_bar = st.progress(0, text="Starting upload...")
        results = []
        for idx, file in enumerate(uploaded_files):
            pct = int((idx / len(uploaded_files)) * 100)
            progress_bar.progress(pct, text=f"Processing {file.name}…")

            with st.spinner(f"Uploading {file.name}…"):
                result = upload_resume(file)

            if result:
                resume_id = result.get("id", "")
                parsed_data = None
                skills_data = None

                if run_parse and resume_id:
                    with st.spinner(f"Parsing {file.name}…"):
                        parsed_data = parse_resume(resume_id)

                if run_skills and resume_id:
                    with st.spinner(f"Extracting skills from {file.name}…"):
                        skills_data = extract_skills(resume_id)

                results.append({
                    "file": file.name,
                    "resume_id": resume_id,
                    "status": "✅ Success",
                    "result": result,
                    "parsed": parsed_data,
                    "skills": skills_data,
                })
            else:
                results.append({
                    "file": file.name,
                    "resume_id": None,
                    "status": "❌ Failed",
                    "result": None,
                    "parsed": None,
                    "skills": None,
                })

        progress_bar.progress(100, text="All files processed!")

        # ── Results table ──────────────────────────────────────────────────
        st.markdown("---")
        st.markdown("### Processing Results")

        for r in results:
            status_color = "#10b981" if "✅" in r["status"] else "#ef4444"
            with st.expander(
                f"{r['status']}  **{r['file']}**  —  ID: `{r['resume_id'] or 'N/A'}`",
                expanded=True,
            ):
                if r["result"]:
                    col1, col2 = st.columns(2)
                    with col1:
                        st.markdown("**Upload Response**")
                        st.json(r["result"])
                    with col2:
                        if r["parsed"]:
                            st.markdown("**Parsed Data**")
                            st.json(r["parsed"])
                        if r["skills"]:
                            st.markdown("**Extracted Skills**")
                            skills_list = r["skills"].get("skills", [])
                            if skills_list:
                                badges = "".join(skill_badge(s.get("name", s) if isinstance(s, dict) else s) for s in skills_list)
                                st.markdown(badges, unsafe_allow_html=True)
                            else:
                                st.json(r["skills"])

# ── Recent resumes ────────────────────────────────────────────────────────────
st.markdown("---")
st.markdown("### 📋 All Uploaded Resumes")

col_refresh, _ = st.columns([1, 5])
with col_refresh:
    refresh = st.button("🔄 Refresh", key="btn_refresh_list")

with st.spinner("Loading resumes…"):
    resumes = list_resumes()

if resumes:
    rows = []
    for r in resumes:
        rows.append({
            "ID": str(r.get("id", ""))[:8] + "…",
            "Full ID": str(r.get("id", "")),
            "Filename": r.get("filename", "N/A"),
            "Candidate": f"{r.get('first_name', '')} {r.get('last_name', '')}".strip() or "Unknown",
            "Email": r.get("email", "—"),
            "Parsed": "✅" if r.get("is_parsed") else "⏳",
            "Uploaded At": str(r.get("created_at", ""))[:19].replace("T", " "),
        })
    df = pd.DataFrame(rows).drop(columns=["Full ID"])
    st.dataframe(df, use_container_width=True, hide_index=True)

    # Quick re-parse single resume
    st.markdown("#### ⚡ Quick Actions")
    resume_ids = [r.get("id") for r in resumes if r.get("id")]
    resume_labels = [
        f"{r.get('filename', 'N/A')} ({str(r.get('id',''))[:8]})"
        for r in resumes
    ]
    if resume_ids:
        sel_label = st.selectbox("Select resume for quick action:", resume_labels, key="quick_action_sel")
        sel_idx = resume_labels.index(sel_label)
        sel_id = resume_ids[sel_idx]

        qa1, qa2 = st.columns(2)
        with qa1:
            if st.button("🔬 Re-Parse", key="btn_reparse"):
                with st.spinner("Parsing…"):
                    res = parse_resume(str(sel_id))
                if res:
                    st.success("Parsing complete!")
                    st.json(res)
        with qa2:
            if st.button("🧠 Re-Extract Skills", key="btn_reskills"):
                with st.spinner("Extracting skills…"):
                    res = extract_skills(str(sel_id))
                if res:
                    st.success("Skills extracted!")
                    skills_list = res.get("skills", [])
                    badges = "".join(
                        skill_badge(s.get("name", s) if isinstance(s, dict) else s)
                        for s in skills_list
                    )
                    st.markdown(badges, unsafe_allow_html=True)
else:
    st.info("No resumes uploaded yet. Upload your first resume above!")

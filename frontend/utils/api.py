import requests
import streamlit as st
from typing import Optional, Dict, Any, List

BASE_URL = "http://localhost:8000/api/v1"

# ─────────────────────────── helpers ────────────────────────────────────────

def get_headers() -> Dict[str, str]:
    token = st.session_state.get("token")
    if token:
        return {"Authorization": f"Bearer {token}"}
    return {}


def _handle(response: requests.Response) -> Optional[Any]:
    """Parse JSON if OK, otherwise surface the error."""
    if response.status_code in (200, 201):
        return response.json()
    # surface backend error messages gracefully
    try:
        detail = response.json().get("detail", response.text)
    except Exception:
        detail = response.text
    st.toast(f"⚠️ API Error {response.status_code}: {detail}", icon="🔴")
    return None


# ─────────────────────────── auth ───────────────────────────────────────────

def login(email: str, password: str) -> Optional[str]:
    """Returns access_token or None."""
    try:
        resp = requests.post(
            f"{BASE_URL}/auth/login",
            data={"username": email, "password": password},
            timeout=10,
        )
        if resp.status_code == 200:
            return resp.json().get("access_token")
        return None
    except requests.exceptions.ConnectionError:
        st.error("🔌 Cannot connect to backend. Is the FastAPI server running on port 8000?")
        return None


def register(email: str, password: str, full_name: str) -> Optional[Dict]:
    try:
        resp = requests.post(
            f"{BASE_URL}/auth/register",
            json={"email": email, "password": password, "full_name": full_name},
            timeout=10,
        )
        return _handle(resp)
    except requests.exceptions.ConnectionError:
        st.error("🔌 Backend connection failed.")
        return None


# ─────────────────────────── resumes ────────────────────────────────────────

def upload_resume(file) -> Optional[Dict]:
    try:
        files = {"file": (file.name, file, file.type)}
        resp = requests.post(
            f"{BASE_URL}/resumes/upload",
            files=files,
            headers=get_headers(),
            timeout=60,
        )
        return _handle(resp)
    except requests.exceptions.ConnectionError:
        st.error("🔌 Backend connection failed.")
        return None


def list_resumes() -> List[Dict]:
    try:
        resp = requests.get(f"{BASE_URL}/resumes/", headers=get_headers(), timeout=10)
        data = _handle(resp)
        return data if isinstance(data, list) else []
    except requests.exceptions.ConnectionError:
        return []


def get_resume(resume_id: str) -> Optional[Dict]:
    try:
        resp = requests.get(f"{BASE_URL}/resumes/{resume_id}", headers=get_headers(), timeout=10)
        return _handle(resp)
    except requests.exceptions.ConnectionError:
        return None


def parse_resume(resume_id: str) -> Optional[Dict]:
    try:
        resp = requests.post(
            f"{BASE_URL}/resumes/{resume_id}/parse",
            headers=get_headers(),
            timeout=60,
        )
        return _handle(resp)
    except requests.exceptions.ConnectionError:
        return None


def extract_skills(resume_id: str) -> Optional[Dict]:
    try:
        resp = requests.post(
            f"{BASE_URL}/resumes/{resume_id}/extract-skills",
            headers=get_headers(),
            timeout=60,
        )
        return _handle(resp)
    except requests.exceptions.ConnectionError:
        return None


# ─────────────────────────── candidates ─────────────────────────────────────

def list_candidates(skip: int = 0, limit: int = 100) -> List[Dict]:
    try:
        resp = requests.get(
            f"{BASE_URL}/resumes/",
            params={"skip": skip, "limit": limit},
            headers=get_headers(),
            timeout=10,
        )
        data = _handle(resp)
        return data if isinstance(data, list) else []
    except requests.exceptions.ConnectionError:
        return []


# ─────────────────────────── matching ───────────────────────────────────────

def compute_match(resume_id: str, job_description: str) -> Optional[Dict]:
    try:
        resp = requests.post(
            f"{BASE_URL}/matching/compute",
            json={"resume_id": resume_id, "job_description": job_description},
            headers=get_headers(),
            timeout=60,
        )
        return _handle(resp)
    except requests.exceptions.ConnectionError:
        return None


def batch_match(job_description: str) -> Optional[List[Dict]]:
    try:
        resp = requests.post(
            f"{BASE_URL}/matching/batch",
            json={"job_description": job_description},
            headers=get_headers(),
            timeout=120,
        )
        data = _handle(resp)
        return data if isinstance(data, list) else []
    except requests.exceptions.ConnectionError:
        return []


# ─────────────────────────── ranking ────────────────────────────────────────

def rank_candidates(job_id: str) -> List[Dict]:
    try:
        resp = requests.post(
            f"{BASE_URL}/ranking/jobs/{job_id}/rank",
            headers=get_headers(),
            timeout=60,
        )
        data = _handle(resp)
        return data if isinstance(data, list) else []
    except requests.exceptions.ConnectionError:
        return []


def get_all_scores() -> List[Dict]:
    """Fetch all candidate scores for ranking display."""
    try:
        resp = requests.get(
            f"{BASE_URL}/ranking/scores",
            headers=get_headers(),
            timeout=10,
        )
        data = _handle(resp)
        return data if isinstance(data, list) else []
    except requests.exceptions.ConnectionError:
        return []


# ─────────────────────────── skill gap ──────────────────────────────────────

def analyze_gap(resume_id: str, job_description: str) -> Optional[Dict]:
    try:
        resp = requests.post(
            f"{BASE_URL}/gap/analyze",
            json={"resume_id": resume_id, "job_description": job_description},
            headers=get_headers(),
            timeout=60,
        )
        return _handle(resp)
    except requests.exceptions.ConnectionError:
        return None


# ─────────────────────────── summary ────────────────────────────────────────

def generate_summary(resume_id: str) -> Optional[Dict]:
    try:
        resp = requests.post(
            f"{BASE_URL}/summary/{resume_id}/generate",
            headers=get_headers(),
            timeout=120,
        )
        return _handle(resp)
    except requests.exceptions.ConnectionError:
        return None


def get_summary(resume_id: str) -> Optional[Dict]:
    try:
        resp = requests.get(
            f"{BASE_URL}/summary/{resume_id}",
            headers=get_headers(),
            timeout=10,
        )
        return _handle(resp)
    except requests.exceptions.ConnectionError:
        return None


# ─────────────────────────── interviews ─────────────────────────────────────

def list_interviews() -> List[Dict]:
    try:
        resp = requests.get(
            f"{BASE_URL}/interviews/",
            headers=get_headers(),
            timeout=10,
        )
        data = _handle(resp)
        return data if isinstance(data, list) else []
    except requests.exceptions.ConnectionError:
        return []


def start_interview(resume_id: str, job_description: str, mode: str, difficulty: str) -> Optional[Dict]:
    try:
        resp = requests.post(
            f"{BASE_URL}/interviews/start",
            json={
                "resume_id": resume_id,
                "job_description": job_description,
                "mode": mode,
                "difficulty": difficulty,
            },
            headers=get_headers(),
            timeout=30,
        )
        return _handle(resp)
    except requests.exceptions.ConnectionError:
        return None


def get_interview(interview_id: str) -> Optional[Dict]:
    try:
        resp = requests.get(
            f"{BASE_URL}/interviews/{interview_id}",
            headers=get_headers(),
            timeout=10,
        )
        return _handle(resp)
    except requests.exceptions.ConnectionError:
        return None


# ─────────────────────────── copilot ────────────────────────────────────────

def chat_copilot(session_id: str, message: str) -> Optional[Dict]:
    try:
        resp = requests.post(
            f"{BASE_URL}/copilot/chat",
            json={"session_id": session_id, "message": message},
            headers=get_headers(),
            timeout=120,
        )
        return _handle(resp)
    except requests.exceptions.ConnectionError:
        return None


def get_copilot_history(session_id: str) -> List[Dict]:
    try:
        resp = requests.get(
            f"{BASE_URL}/copilot/history/{session_id}",
            headers=get_headers(),
            timeout=10,
        )
        data = _handle(resp)
        return data if isinstance(data, list) else []
    except requests.exceptions.ConnectionError:
        return []


# ─────────────────────────── analytics ──────────────────────────────────────

def get_analytics_overview() -> Optional[Dict]:
    try:
        resp = requests.get(
            f"{BASE_URL}/analytics/overview",
            headers=get_headers(),
            timeout=10,
        )
        return _handle(resp)
    except requests.exceptions.ConnectionError:
        return None


def get_skills_frequency() -> List[Dict]:
    try:
        resp = requests.get(
            f"{BASE_URL}/analytics/skills",
            headers=get_headers(),
            timeout=10,
        )
        data = _handle(resp)
        return data if isinstance(data, list) else []
    except requests.exceptions.ConnectionError:
        return []

"""
NLP Parsing Engine.

The core AI logic for extracting structured data from raw resume text.
Uses a combination of:
1. Regex Matchers — Emails, phones, URLs (high precision).
2. spaCy NER — Person name extraction.
3. Section Boundary Heuristics — Splitting resume into Education, Experience,
   Skills, Projects, Certifications, and Achievements blocks.
"""
import re
from typing import Optional
from loguru import logger


# ---------------------------------------------------------------------------
# Section Header Keywords
# ---------------------------------------------------------------------------
SECTION_HEADERS = {
    "skills": [
        r"skills", r"technical skills", r"core competencies",
        r"proficiencies", r"technologies", r"tools",
    ],
    "education": [
        r"education", r"academic background", r"qualifications",
        r"academic qualifications", r"degrees",
    ],
    "experience": [
        r"experience", r"work experience", r"professional experience",
        r"employment history", r"work history",
    ],
    "certifications": [
        r"certifications", r"certificates", r"licenses",
        r"professional certifications", r"credentials",
    ],
    "projects": [
        r"projects", r"personal projects", r"academic projects",
        r"key projects", r"notable projects",
    ],
    "achievements": [
        r"achievements", r"awards", r"honors", r"accomplishments",
        r"recognition",
    ],
}


# ---------------------------------------------------------------------------
# Regex Patterns
# ---------------------------------------------------------------------------
EMAIL_PATTERN = re.compile(
    r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}",
    re.IGNORECASE,
)
PHONE_PATTERN = re.compile(
    r"(?:\+?\d{1,3}[\s\-.]?)?\(?\d{2,4}\)?[\s\-.]?\d{3,5}[\s\-.]?\d{3,5}",
)
LINKEDIN_PATTERN = re.compile(
    r"(?:https?://)?(?:www\.)?linkedin\.com/in/[\w\-]+/?",
    re.IGNORECASE,
)
GITHUB_PATTERN = re.compile(
    r"(?:https?://)?(?:www\.)?github\.com/[\w\-]+/?",
    re.IGNORECASE,
)


# ---------------------------------------------------------------------------
# Entity Extraction
# ---------------------------------------------------------------------------
def extract_email(text: str) -> Optional[str]:
    match = EMAIL_PATTERN.search(text)
    return match.group(0) if match else None


def extract_phone(text: str) -> Optional[str]:
    match = PHONE_PATTERN.search(text)
    if match:
        phone = match.group(0).strip()
        # Filter out short or irrelevant number-like matches
        digits_only = re.sub(r"\D", "", phone)
        if len(digits_only) >= 7:
            return phone
    return None


def extract_linkedin(text: str) -> Optional[str]:
    match = LINKEDIN_PATTERN.search(text)
    return match.group(0) if match else None


def extract_github(text: str) -> Optional[str]:
    match = GITHUB_PATTERN.search(text)
    return match.group(0) if match else None


def extract_name_spacy(text: str) -> Optional[str]:
    """
    Use spaCy NER to extract the person's name.
    Typically appears in the first few lines of a resume.
    """
    try:
        import spacy

        nlp = spacy.load("en_core_web_sm")
        # Only process the first ~500 chars for name extraction (header area)
        header = text[:500]
        doc = nlp(header)

        for ent in doc.ents:
            if ent.label_ == "PERSON":
                return ent.text
    except Exception as e:
        logger.warning(f"spaCy name extraction failed: {e}")
    return None


def extract_name_heuristic(text: str) -> Optional[str]:
    """
    Fallback heuristic: treat the very first non-empty line as the name.
    Most resumes put the person's name at the top.
    """
    lines = text.strip().split("\n")
    for line in lines:
        stripped = line.strip()
        if stripped and len(stripped) < 60 and not EMAIL_PATTERN.search(stripped):
            return stripped
    return None


# ---------------------------------------------------------------------------
# Section Chunking
# ---------------------------------------------------------------------------
def _build_section_regex() -> re.Pattern:
    """Build a single regex that matches any known section header."""
    all_keywords = []
    for keywords in SECTION_HEADERS.values():
        all_keywords.extend(keywords)
    # Match these headers at the start of a line (possibly with bullets/numbers)
    pattern = r"^\s*(?:[\d.)\-•]*\s*)?(" + "|".join(all_keywords) + r")\s*[:\-]?\s*$"
    return re.compile(pattern, re.IGNORECASE | re.MULTILINE)


def _classify_header(header_text: str) -> Optional[str]:
    """Map a matched header string to its canonical section name."""
    header_lower = header_text.strip().lower()
    for section, keywords in SECTION_HEADERS.items():
        for kw in keywords:
            if re.fullmatch(kw, header_lower, re.IGNORECASE):
                return section
    return None


def chunk_sections(text: str) -> dict[str, str]:
    """
    Split the raw resume text into sections based on header keywords.
    Returns a dict like {'skills': '...', 'education': '...', ...}.
    """
    section_regex = _build_section_regex()
    matches = list(section_regex.finditer(text))

    sections: dict[str, str] = {}

    for i, match in enumerate(matches):
        section_name = _classify_header(match.group(1))
        if not section_name:
            continue
        start = match.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        content = text[start:end].strip()
        if content:
            sections[section_name] = content

    return sections


# ---------------------------------------------------------------------------
# Section-Specific Parsers
# ---------------------------------------------------------------------------
def parse_skills(raw: str) -> list[str]:
    """
    Extract individual skills from the skills section.
    Handles comma-separated, pipe-separated, bullet-pointed, or newline lists.
    """
    # Try splitting by common delimiters
    items = re.split(r"[,|•●▪➤\n]+", raw)
    skills = []
    for item in items:
        cleaned = item.strip().strip("-–—").strip()
        if cleaned and len(cleaned) < 80:
            skills.append(cleaned)
    return skills


def parse_section_bullets(raw: str) -> list[str]:
    """
    Parse a section into bullet points.
    Used for education, experience, certifications, projects, achievements.
    """
    lines = raw.split("\n")
    entries: list[str] = []
    current_entry = ""

    for line in lines:
        stripped = line.strip()
        if not stripped:
            if current_entry:
                entries.append(current_entry.strip())
                current_entry = ""
            continue

        # Detect if this line starts a new bullet or entry
        if re.match(r"^[\-•●▪➤\d.)]+\s", stripped) or (
            stripped[0].isupper() and current_entry
        ):
            if current_entry:
                entries.append(current_entry.strip())
            current_entry = stripped
        else:
            current_entry += " " + stripped

    if current_entry:
        entries.append(current_entry.strip())

    return entries


# ---------------------------------------------------------------------------
# Main Parse Function
# ---------------------------------------------------------------------------
def parse_resume_text(raw_text: str) -> dict:
    """
    Main NLP engine entry point.

    Takes raw resume text and returns a structured dictionary with:
    - name, email, phone, linkedin, github
    - skills (list), education (list), experience (list)
    - certifications (list), projects (list), achievements (list)
    """
    logger.info("Starting NLP resume parsing...")

    # 1. Contact Information
    name = extract_name_spacy(raw_text)
    if not name:
        name = extract_name_heuristic(raw_text)
        logger.debug("Fell back to heuristic name extraction.")

    email = extract_email(raw_text)
    phone = extract_phone(raw_text)
    linkedin = extract_linkedin(raw_text)
    github = extract_github(raw_text)

    # 2. Section Chunking
    sections = chunk_sections(raw_text)
    logger.debug(f"Detected sections: {list(sections.keys())}")

    # 3. Section-Specific Parsing
    skills = parse_skills(sections.get("skills", "")) if "skills" in sections else []
    education = parse_section_bullets(sections.get("education", "")) if "education" in sections else []
    experience = parse_section_bullets(sections.get("experience", "")) if "experience" in sections else []
    certifications = parse_section_bullets(sections.get("certifications", "")) if "certifications" in sections else []
    projects = parse_section_bullets(sections.get("projects", "")) if "projects" in sections else []
    achievements = parse_section_bullets(sections.get("achievements", "")) if "achievements" in sections else []

    result = {
        "name": name or "",
        "email": email or "",
        "phone": phone or "",
        "linkedin": linkedin or "",
        "github": github or "",
        "skills": skills,
        "education": education,
        "experience": experience,
        "certifications": certifications,
        "projects": projects,
        "achievements": achievements,
    }

    logger.info(
        f"Parsing complete. Extracted: name={bool(name)}, email={bool(email)}, "
        f"skills={len(skills)}, education={len(education)}, experience={len(experience)}"
    )
    return result

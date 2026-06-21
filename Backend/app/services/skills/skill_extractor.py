"""
Skill Extraction NLP Pipeline.

A multi-strategy extraction engine that identifies technical and soft skills
from raw resume text. Uses three complementary approaches:

1. **Dictionary Matching** — High precision. Matches known skills from the
   taxonomy using multi-word-aware scanning with word boundary enforcement.
2. **spaCy NER + POS Tagging** — Catches domain-specific proper nouns and
   noun phrases that the dictionary may miss (e.g., proprietary tools,
   niche frameworks).
3. **NLTK Bigram/Trigram Extraction** — Discovers compound skill names
   (e.g., "machine learning", "data engineering") that single-token
   matching would miss.

The pipeline deduplicates, normalizes, and categorizes every extracted skill
against the skill taxonomy dictionary.
"""
import re
from collections import Counter
from loguru import logger

from app.services.skills.skill_dictionary import (
    SKILL_TAXONOMY,
    SKILL_TO_CATEGORY,
    get_all_skill_names,
    get_category,
)


# ---------------------------------------------------------------------------
# Normalization Helpers
# ---------------------------------------------------------------------------
def _normalize(text: str) -> str:
    """Lowercase and collapse whitespace."""
    return re.sub(r"\s+", " ", text.strip().lower())


def _is_valid_skill(token: str) -> bool:
    """Filter out noise — too short, purely numeric, or stopword-like."""
    if len(token) < 2:
        return False
    if token.isdigit():
        return False
    # Common noise words that appear in resumes
    noise = {
        "the", "and", "for", "with", "using", "used", "also",
        "from", "into", "about", "over", "under", "between",
        "such", "including", "etc", "various", "strong",
        "good", "excellent", "proficient", "experienced",
        "years", "year", "months", "month", "work", "worked",
    }
    return token not in noise


# ---------------------------------------------------------------------------
# Strategy 1: Dictionary-Based Matching
# ---------------------------------------------------------------------------
def _extract_by_dictionary(text: str) -> dict[str, str]:
    """
    Scan the entire resume text for known skills from the taxonomy.
    Uses longest-match-first to handle multi-word skills
    (e.g., "machine learning" before "machine").

    Returns:
        dict mapping matched skill name -> category
    """
    normalized_text = _normalize(text)
    matches: dict[str, str] = {}

    # Sort skills by word count descending (longest first) to avoid
    # partial matches. E.g., "react native" should match before "react".
    all_skills = sorted(get_all_skill_names(), key=lambda s: len(s.split()), reverse=True)

    for skill_name in all_skills:
        # Build word-boundary regex for multi-word and single-word skills
        escaped = re.escape(skill_name)
        # Use word boundaries but account for skills with special chars
        pattern = r"(?<![a-zA-Z0-9_\-])" + escaped + r"(?![a-zA-Z0-9_\-])"

        if re.search(pattern, normalized_text):
            canonical = skill_name.lower()
            if canonical not in matches:
                matches[canonical] = get_category(canonical)

    return matches


# ---------------------------------------------------------------------------
# Strategy 2: spaCy NER + Noun Phrase Extraction
# ---------------------------------------------------------------------------
def _extract_by_spacy(text: str) -> list[str]:
    """
    Use spaCy's NER and noun chunk extraction to discover skills not in
    the dictionary — especially proprietary tools, platform names, and
    domain-specific terminology tagged as ORG, PRODUCT, or GPE entities.

    Returns:
        list of candidate skill strings (unvalidated, needs filtering)
    """
    candidates: list[str] = []
    try:
        import spacy
        nlp = spacy.load("en_core_web_sm")

        doc = nlp(text[:10000])  # Process up to 10k chars for performance

        # Named entities that are likely tools/platforms
        relevant_labels = {"ORG", "PRODUCT", "WORK_OF_ART", "LAW"}
        for ent in doc.ents:
            if ent.label_ in relevant_labels:
                cleaned = _normalize(ent.text)
                if _is_valid_skill(cleaned) and len(cleaned) < 50:
                    candidates.append(cleaned)

        # Noun chunks that could be skill phrases
        for chunk in doc.noun_chunks:
            # Filter: only keep chunks that contain at least one
            # proper noun or technical-looking token
            has_tech_token = any(
                token.pos_ in ("PROPN", "NOUN") and len(token.text) > 2
                for token in chunk
            )
            if has_tech_token:
                cleaned = _normalize(chunk.text)
                if _is_valid_skill(cleaned) and 2 < len(cleaned) < 50:
                    candidates.append(cleaned)

    except Exception as e:
        logger.warning(f"spaCy skill extraction failed: {e}")

    return candidates


# ---------------------------------------------------------------------------
# Strategy 3: NLTK N-gram Extraction
# ---------------------------------------------------------------------------
def _extract_by_ngrams(text: str) -> list[str]:
    """
    Use NLTK tokenization and n-gram generation to find compound skill
    names (bigrams and trigrams) that match the taxonomy.

    This catches skills like "spring boot", "react native", "cloud run"
    that require multi-token matching.

    Returns:
        list of matched n-gram skill strings
    """
    matches: list[str] = []
    try:
        import nltk
        from nltk.tokenize import word_tokenize
        from nltk.util import ngrams

        # Ensure punkt tokenizer data is available
        try:
            nltk.data.find("tokenizers/punkt_tab")
        except LookupError:
            nltk.download("punkt_tab", quiet=True)

        tokens = word_tokenize(_normalize(text))
        all_skills = get_all_skill_names()

        # Check bigrams
        for bigram in ngrams(tokens, 2):
            phrase = " ".join(bigram)
            if phrase in all_skills:
                matches.append(phrase)

        # Check trigrams
        for trigram in ngrams(tokens, 3):
            phrase = " ".join(trigram)
            if phrase in all_skills:
                matches.append(phrase)

    except Exception as e:
        logger.warning(f"NLTK n-gram extraction failed: {e}")

    return matches


# ---------------------------------------------------------------------------
# Confidence Scoring
# ---------------------------------------------------------------------------
def _compute_confidence(
    skill_name: str,
    in_dictionary: bool,
    occurrence_count: int,
    in_skills_section: bool,
) -> float:
    """
    Compute a confidence score (0.0 – 1.0) for an extracted skill.

    Factors:
    - Dictionary match: +0.5 base confidence
    - Found in Skills section: +0.3
    - Multiple occurrences: up to +0.2
    """
    score = 0.0
    if in_dictionary:
        score += 0.5
    if in_skills_section:
        score += 0.3
    # Occurrence bonus: caps at 0.2 for 3+ mentions
    score += min(occurrence_count * 0.07, 0.2)
    return min(round(score, 2), 1.0)


# ---------------------------------------------------------------------------
# Skills Section Isolator
# ---------------------------------------------------------------------------
def _extract_skills_section(text: str) -> str:
    """
    Attempt to isolate the 'Skills' or 'Technical Skills' section from
    the resume for higher-confidence extraction.
    """
    patterns = [
        r"(?i)(?:^|\n)\s*(?:technical\s+)?skills?\s*[:\-]?\s*\n(.*?)(?=\n\s*[A-Z][a-z]+\s*[:\-]?\s*\n|\Z)",
        r"(?i)(?:^|\n)\s*(?:core\s+)?competencies\s*[:\-]?\s*\n(.*?)(?=\n\s*[A-Z][a-z]+\s*[:\-]?\s*\n|\Z)",
        r"(?i)(?:^|\n)\s*technologies\s*[:\-]?\s*\n(.*?)(?=\n\s*[A-Z][a-z]+\s*[:\-]?\s*\n|\Z)",
    ]
    for pattern in patterns:
        match = re.search(pattern, text, re.DOTALL)
        if match:
            return match.group(1)
    return ""


# ---------------------------------------------------------------------------
# Main Pipeline Entry Point
# ---------------------------------------------------------------------------
def extract_skills(raw_text: str) -> dict:
    """
    Run the full skill extraction pipeline on raw resume text.

    Returns a structured dict:
    {
        "categorized_skills": {
            "programming_languages": [{"name": "python", "confidence": 0.9}, ...],
            "frameworks": [...],
            "databases": [...],
            "cloud_technologies": [...],
            "ai_ml": [...],
            "tools": [...],
            "soft_skills": [...],
        },
        "all_skills": [
            {"name": "python", "category": "programming_languages", "confidence": 0.9},
            ...
        ],
        "total_count": 25,
        "category_counts": {"programming_languages": 5, ...}
    }
    """
    logger.info("Starting advanced skill extraction pipeline...")

    # Isolate skills section for confidence boosting
    skills_section = _extract_skills_section(raw_text)
    skills_section_lower = _normalize(skills_section) if skills_section else ""

    # --- Strategy 1: Dictionary matching (entire text) ---
    dict_matches = _extract_by_dictionary(raw_text)
    logger.debug(f"Dictionary matching found {len(dict_matches)} skills")

    # --- Strategy 2: spaCy NER candidates ---
    spacy_candidates = _extract_by_spacy(raw_text)
    logger.debug(f"spaCy found {len(spacy_candidates)} candidates")

    # --- Strategy 3: NLTK n-grams ---
    ngram_matches = _extract_by_ngrams(raw_text)
    logger.debug(f"NLTK n-grams found {len(ngram_matches)} matches")

    # --- Merge and Deduplicate ---
    # Start with high-confidence dictionary matches
    merged: dict[str, str] = dict(dict_matches)

    # Add spaCy candidates only if they match the dictionary
    for candidate in spacy_candidates:
        normalized = candidate.lower()
        if normalized in SKILL_TO_CATEGORY and normalized not in merged:
            merged[normalized] = SKILL_TO_CATEGORY[normalized]

    # Add n-gram matches
    for ngram in ngram_matches:
        if ngram not in merged:
            merged[ngram] = get_category(ngram)

    # --- Count occurrences for confidence ---
    text_lower = _normalize(raw_text)
    occurrence_counts: Counter = Counter()
    for skill_name in merged:
        escaped = re.escape(skill_name)
        occurrence_counts[skill_name] = len(re.findall(escaped, text_lower))

    # --- Build categorized output ---
    categorized: dict[str, list[dict]] = {
        "programming_languages": [],
        "frameworks": [],
        "databases": [],
        "cloud_technologies": [],
        "ai_ml": [],
        "tools": [],
        "soft_skills": [],
    }

    all_skills: list[dict] = []

    for skill_name, category in sorted(merged.items()):
        in_skills_section = skill_name in skills_section_lower if skills_section_lower else False
        in_dict = skill_name in SKILL_TO_CATEGORY

        confidence = _compute_confidence(
            skill_name, in_dict, occurrence_counts[skill_name], in_skills_section
        )

        skill_record = {
            "name": skill_name,
            "category": category,
            "confidence": confidence,
        }

        all_skills.append(skill_record)

        if category in categorized:
            categorized[category].append({
                "name": skill_name,
                "confidence": confidence,
            })

    # Sort each category by confidence descending
    for cat_skills in categorized.values():
        cat_skills.sort(key=lambda s: s["confidence"], reverse=True)

    category_counts = {cat: len(skills) for cat, skills in categorized.items()}

    result = {
        "categorized_skills": categorized,
        "all_skills": all_skills,
        "total_count": len(all_skills),
        "category_counts": category_counts,
    }

    logger.info(
        f"Skill extraction complete. Total: {result['total_count']} skills across "
        f"{sum(1 for c in category_counts.values() if c > 0)} categories"
    )
    return result

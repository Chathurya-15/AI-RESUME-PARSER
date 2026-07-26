"""
utils/resume_parser.py
======================
Core NLP + regex parsing logic.

Extracts:
  - Full name          (spaCy PERSON entity, then heuristic fallback)
  - Email address      (regex)
  - Phone number       (regex, multiple formats)
  - Skills             (keyword match against a curated list)
  - Education          (keyword-anchored line extraction)
  - Experience         (keyword-anchored line extraction)
"""

from __future__ import annotations

import re
from typing import Any

# spaCy — Named Entity Recognition for name extraction
try:
    import spacy

    _nlp = spacy.load("en_core_web_sm")
except OSError:
    # Model not downloaded yet — graceful degradation
    _nlp = None
except ImportError:
    _nlp = None


# ─────────────────────────────────────────────
#  SKILLS KNOWLEDGE BASE
# ─────────────────────────────────────────────
# Curated list of common technical and soft skills.
# Keys are lowercase for case-insensitive matching.
_SKILLS_DB: list[str] = [
    # Programming Languages
    "python", "java", "javascript", "typescript", "c", "c++", "c#",
    "r", "go", "golang", "rust", "swift", "kotlin", "scala", "ruby",
    "php", "perl", "matlab", "bash", "shell", "powershell",
    # Web / Frontend
    "html", "css", "html5", "css3", "react", "reactjs", "react.js",
    "angular", "angularjs", "vue", "vuejs", "vue.js", "next.js", "nuxt.js",
    "svelte", "jquery", "bootstrap", "tailwind", "sass", "less", "webpack",
    # Backend / Frameworks
    "node.js", "nodejs", "express", "django", "flask", "fastapi",
    "spring", "spring boot", "laravel", "rails", "ruby on rails",
    "asp.net", ".net", "dotnet",
    # Databases
    "sql", "mysql", "postgresql", "postgres", "sqlite", "mongodb",
    "redis", "cassandra", "dynamodb", "elasticsearch", "oracle",
    "mariadb", "firebase", "supabase",
    # Data Science / ML / AI
    "machine learning", "deep learning", "neural networks",
    "natural language processing", "nlp", "computer vision",
    "data science", "data analysis", "data visualization",
    "tensorflow", "keras", "pytorch", "scikit-learn", "sklearn",
    "pandas", "numpy", "matplotlib", "seaborn", "plotly",
    "hugging face", "transformers", "opencv", "nltk", "spacy",
    # Cloud & DevOps
    "aws", "azure", "gcp", "google cloud", "docker", "kubernetes",
    "terraform", "ansible", "jenkins", "ci/cd", "github actions",
    "linux", "unix", "nginx", "apache", "heroku", "vercel", "netlify",
    # Tools & Practices
    "git", "github", "gitlab", "bitbucket", "jira", "confluence",
    "agile", "scrum", "kanban", "rest", "restful", "graphql",
    "microservices", "api", "soap", "oauth", "jwt",
    # Mobile
    "android", "ios", "react native", "flutter", "xamarin",
    # Soft Skills
    "communication", "teamwork", "leadership", "problem solving",
    "critical thinking", "time management", "project management",
    # Design / Other
    "figma", "adobe xd", "photoshop", "illustrator", "ux", "ui",
    "blockchain", "solidity", "cybersecurity", "penetration testing",
]

# Build a sorted-by-length list (longest first) to avoid partial matches
# e.g. match "machine learning" before "machine"
_SKILLS_SORTED: list[str] = sorted(_SKILLS_DB, key=len, reverse=True)

# Section header keywords used to detect resume sections
_EDUCATION_KEYWORDS: list[str] = [
    "education", "academic", "qualification", "degree", "university",
    "college", "school", "b.tech", "b.e.", "m.tech", "mba", "bsc", "msc",
    "bachelor", "master", "doctorate", "phd", "diploma",
]

_EXPERIENCE_KEYWORDS: list[str] = [
    "experience", "employment", "work history", "career",
    "professional background", "internship", "job", "position",
    "organisation", "organization", "company", "responsibilities",
]


# ─────────────────────────────────────────────
#  PUBLIC FUNCTION
# ─────────────────────────────────────────────
def parse_resume(text: str) -> dict[str, Any]:
    """
    Parse raw résumé text and return a structured dictionary.

    Parameters
    ----------
    text : str
        Plain text extracted from the PDF.

    Returns
    -------
    dict with keys: name, email, phone, skills, education, experience
    """
    if not text or not text.strip():
        return {}

    return {
        "name":       _extract_name(text),
        "email":      _extract_email(text),
        "phone":      _extract_phone(text),
        "skills":     _extract_skills(text),
        "education":  _extract_section(text, _EDUCATION_KEYWORDS),
        "experience": _extract_section(text, _EXPERIENCE_KEYWORDS),
    }


# ─────────────────────────────────────────────
#  NAME EXTRACTION
# ─────────────────────────────────────────────
def _extract_name(text: str) -> str:
    """
    Try spaCy PERSON entity first; fall back to the first capitalised line
    at the top of the document.
    """
    # ── spaCy NER ─────────────────────────────
    if _nlp is not None:
        # Limit text to first 500 chars for speed — names appear at the top
        doc = _nlp(text[:500])
        for ent in doc.ents:
            if ent.label_ == "PERSON":
                candidate = ent.text.strip()
                # Must look like a real name (2–5 words, each capitalised)
                words = candidate.split()
                if (
                    2 <= len(words) <= 5
                    and all(w[0].isupper() for w in words if w)
                ):
                    return candidate

    # ── Heuristic fallback ────────────────────
    # Take the first non-empty line that looks like a name
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        # Skip lines that are clearly not names
        if any(
            c in line for c in ["@", "http", "+", "www", "/", "\\"]
        ):
            continue
        words = line.split()
        if (
            2 <= len(words) <= 5
            and all(w[0].isupper() for w in words if len(w) > 1)
            and not any(kw in line.lower() for kw in [
                "resume", "cv", "curriculum", "vitae", "profile",
                "summary", "objective",
            ])
        ):
            return line

    return ""


# ─────────────────────────────────────────────
#  EMAIL EXTRACTION
# ─────────────────────────────────────────────
_EMAIL_PATTERN = re.compile(
    r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}",
    re.IGNORECASE,
)


def _extract_email(text: str) -> str:
    """Return the first email address found in the text."""
    match = _EMAIL_PATTERN.search(text)
    return match.group().lower() if match else ""


# ─────────────────────────────────────────────
#  PHONE EXTRACTION
# ─────────────────────────────────────────────
_PHONE_PATTERN = re.compile(
    r"""
    (?:
        \+?\d{1,3}          # optional country code
        [\s\-.]?            # optional separator
    )?
    (?:
        \(?\d{3}\)?         # area code (optional parens)
        [\s\-.]             # separator
        \d{3}               # first 3 digits
        [\s\-.]             # separator
        \d{4}               # last 4 digits
    |
        \d{10}              # 10 consecutive digits (Indian format)
    |
        \d{5}[\s\-]\d{5}    # 5-5 split (common in India)
    )
    """,
    re.VERBOSE,
)


def _extract_phone(text: str) -> str:
    """Return the first phone number found in the text."""
    match = _PHONE_PATTERN.search(text)
    if match:
        # Normalise whitespace in the matched string
        return " ".join(match.group().split())
    return ""


# ─────────────────────────────────────────────
#  SKILLS EXTRACTION
# ─────────────────────────────────────────────
def _extract_skills(text: str) -> list[str]:
    """
    Match skills from the knowledge base against the résumé text.

    Uses whole-word / whole-phrase matching to avoid false positives.
    Returns a deduplicated list sorted alphabetically.
    """
    text_lower = text.lower()
    found: set[str] = set()

    for skill in _SKILLS_SORTED:
        # Build a word-boundary pattern for each skill phrase
        # For multi-word skills, use a flexible boundary
        pattern = r"(?<![a-z0-9])" + re.escape(skill) + r"(?![a-z0-9])"
        if re.search(pattern, text_lower):
            found.add(skill.title())  # Title-case for display

    return sorted(found)


# ─────────────────────────────────────────────
#  GENERIC SECTION EXTRACTION
# ─────────────────────────────────────────────
def _extract_section(text: str, keywords: list[str]) -> list[str]:
    """
    Extract lines belonging to a named section (education / experience).

    Strategy
    --------
    1. Split the text into lines.
    2. When a line matches one of the section keywords, start collecting.
    3. Stop collecting when a different known section header is encountered,
       or after a configurable maximum number of lines.
    4. Return the collected lines, cleaned of empty strings.
    """
    # All section-header keywords (union of education + experience lists)
    all_section_kws = set(_EDUCATION_KEYWORDS + _EXPERIENCE_KEYWORDS)

    lines = text.splitlines()
    result: list[str] = []
    in_section = False
    lines_collected = 0
    MAX_LINES = 25  # safeguard — stop if the section is excessively long

    for line in lines:
        stripped = line.strip()
        if not stripped:
            continue

        lower = stripped.lower()

        # Detect whether this line is a section header
        is_section_header = any(kw in lower for kw in all_section_kws)
        is_target_header = any(kw in lower for kw in keywords)

        if is_target_header and not in_section:
            in_section = True
            # Don't add the header line itself — only the content below
            continue

        if in_section:
            # Stop if we hit a different section header
            if is_section_header and not is_target_header:
                break
            if lines_collected >= MAX_LINES:
                break
            result.append(stripped)
            lines_collected += 1

    # Clean up: remove very short fragments (e.g. stray dashes)
    result = [ln for ln in result if len(ln) > 3]
    return result

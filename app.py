"""
AI Resume Parser - Main Streamlit Application
==============================================
Entry point for the web application.
Run with: streamlit run app.py
"""

import streamlit as st
import tempfile
import os

# Local module imports
from utils.pdf_extractor import extract_text_from_pdf
from utils.resume_parser import parse_resume
from utils.validators import validate_pdf_file

# ─────────────────────────────────────────────
#  PAGE CONFIG — must be the very first Streamlit call
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="AI Resume Parser",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ─────────────────────────────────────────────
#  CUSTOM CSS — modern, clean styling
# ─────────────────────────────────────────────
st.markdown("""
<style>
    /* Import Google Font */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

    /* Global */
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    /* Background */
    .stApp {
        background: linear-gradient(135deg, #0f0c29, #302b63, #24243e);
        min-height: 100vh;
    }

    /* Hero header */
    .hero-header {
        text-align: center;
        padding: 3rem 1rem 2rem;
    }
    .hero-title {
        font-size: 3rem;
        font-weight: 700;
        color: #ffffff;
        letter-spacing: -1px;
        margin-bottom: 0.5rem;
    }
    .hero-subtitle {
        font-size: 1.1rem;
        color: #a0a8c3;
        font-weight: 300;
        margin-bottom: 0;
    }
    .hero-accent {
        color: #7c6af7;
    }

    /* Upload card */
    .upload-card {
        background: rgba(255,255,255,0.05);
        border: 2px dashed rgba(124,106,247,0.5);
        border-radius: 16px;
        padding: 2.5rem;
        text-align: center;
        margin: 1.5rem auto;
        max-width: 600px;
        transition: border-color 0.3s;
    }
    .upload-card:hover {
        border-color: #7c6af7;
    }

    /* Result section card */
    .result-card {
        background: rgba(255,255,255,0.07);
        border: 1px solid rgba(255,255,255,0.12);
        border-radius: 16px;
        padding: 1.8rem;
        margin-bottom: 1.2rem;
        backdrop-filter: blur(10px);
    }
    .result-card h3 {
        color: #7c6af7;
        font-size: 0.8rem;
        font-weight: 600;
        letter-spacing: 2px;
        text-transform: uppercase;
        margin-bottom: 0.6rem;
    }
    .result-value {
        color: #ffffff;
        font-size: 1.15rem;
        font-weight: 500;
    }
    .result-value.muted {
        color: #6b7280;
        font-style: italic;
        font-size: 1rem;
        font-weight: 400;
    }

    /* Skill badge */
    .skill-badge {
        display: inline-block;
        background: linear-gradient(135deg, #7c6af7, #5b4fcf);
        color: #ffffff;
        font-size: 0.78rem;
        font-weight: 600;
        padding: 0.3rem 0.85rem;
        border-radius: 99px;
        margin: 0.25rem 0.2rem;
        letter-spacing: 0.3px;
    }

    /* Section divider */
    .section-label {
        color: #a0a8c3;
        font-size: 0.75rem;
        font-weight: 600;
        letter-spacing: 2.5px;
        text-transform: uppercase;
        margin: 2rem 0 1rem;
    }

    /* Experience block */
    .exp-block {
        border-left: 3px solid #7c6af7;
        padding-left: 1rem;
        margin-bottom: 1rem;
        color: #d1d5db;
        font-size: 0.95rem;
        line-height: 1.7;
    }

    /* Education block */
    .edu-block {
        color: #d1d5db;
        font-size: 0.95rem;
        line-height: 1.7;
    }

    /* Success / error alerts */
    .alert-success {
        background: rgba(34,197,94,0.12);
        border: 1px solid rgba(34,197,94,0.35);
        border-radius: 10px;
        padding: 0.9rem 1.2rem;
        color: #86efac;
        font-size: 0.9rem;
        margin-bottom: 1rem;
    }
    .alert-error {
        background: rgba(239,68,68,0.12);
        border: 1px solid rgba(239,68,68,0.35);
        border-radius: 10px;
        padding: 0.9rem 1.2rem;
        color: #fca5a5;
        font-size: 0.9rem;
        margin-bottom: 1rem;
    }

    /* Hide default Streamlit elements */
    #MainMenu, footer, header { visibility: hidden; }

    /* Streamlit uploader overrides */
    .stFileUploader > div {
        background: transparent !important;
        border: none !important;
    }

    /* Spinner color */
    .stSpinner > div {
        border-top-color: #7c6af7 !important;
    }
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
#  HELPER — render one info card
# ─────────────────────────────────────────────
def render_card(label: str, value: str, muted: bool = False) -> None:
    """Render a labelled result card with optional muted style."""
    css_class = "result-value muted" if (not value or muted) else "result-value"
    display = value if value else "Not found"
    st.markdown(
        f"""
        <div class="result-card">
            <h3>{label}</h3>
            <div class="{css_class}">{display}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ─────────────────────────────────────────────
#  HELPER — render skill badges
# ─────────────────────────────────────────────
def render_skills(skills: list) -> None:
    """Render each skill as a coloured badge."""
    if not skills:
        st.markdown(
            '<div class="result-card"><h3>Skills</h3>'
            '<div class="result-value muted">No skills detected</div></div>',
            unsafe_allow_html=True,
        )
        return

    badges = "".join(
        f'<span class="skill-badge">{skill}</span>' for skill in skills
    )
    st.markdown(
        f'<div class="result-card"><h3>Skills ({len(skills)} found)</h3>{badges}</div>',
        unsafe_allow_html=True,
    )


# ─────────────────────────────────────────────
#  HELPER — render multi-line blocks
# ─────────────────────────────────────────────
def render_multiline_card(label: str, items: list, css_class: str) -> None:
    """Render a card that lists multiple items (education / experience)."""
    if not items:
        st.markdown(
            f'<div class="result-card"><h3>{label}</h3>'
            '<div class="result-value muted">Not found</div></div>',
            unsafe_allow_html=True,
        )
        return

    inner = "".join(
        f'<div class="{css_class}">{item}</div>' for item in items
    )
    st.markdown(
        f'<div class="result-card"><h3>{label}</h3>{inner}</div>',
        unsafe_allow_html=True,
    )


# ─────────────────────────────────────────────
#  MAIN APP
# ─────────────────────────────────────────────
def main() -> None:
    """Main function — renders the complete UI and orchestrates parsing."""

    # ── Hero header ──────────────────────────
    st.markdown(
        """
        <div class="hero-header">
            <div class="hero-title">
                <span class="hero-accent">AI</span> Resume Parser
            </div>
            <p class="hero-subtitle">
                Upload a PDF résumé and extract structured information instantly.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # ── File uploader ────────────────────────
    st.markdown('<div class="upload-card">', unsafe_allow_html=True)
    uploaded_file = st.file_uploader(
        "Drop your résumé PDF here",
        type=["pdf"],
        help="Only PDF files are supported. Max size: 10 MB.",
    )
    st.markdown("</div>", unsafe_allow_html=True)

    # ── Stop here if no file uploaded ────────
    if uploaded_file is None:
        st.markdown(
            """
            <div style="text-align:center; color:#6b7280; margin-top:2rem; font-size:0.9rem;">
                Supported format: <strong style="color:#a0a8c3">PDF</strong> · Max size: 10 MB
            </div>
            """,
            unsafe_allow_html=True,
        )
        return

    # ── Validate file before processing ──────
    is_valid, error_msg = validate_pdf_file(uploaded_file)
    if not is_valid:
        st.markdown(
            f'<div class="alert-error">⚠ {error_msg}</div>',
            unsafe_allow_html=True,
        )
        return

    # ── Save to a temporary file, then parse ─
    with st.spinner("Analysing résumé …"):
        try:
            # Write the upload to a temp file so pdfplumber can open it
            with tempfile.NamedTemporaryFile(
                delete=False, suffix=".pdf"
            ) as tmp:
                tmp.write(uploaded_file.read())
                tmp_path = tmp.name

            # Step 1 — extract raw text from PDF
            raw_text, extract_error = extract_text_from_pdf(tmp_path)

            # Step 2 — parse structured fields from raw text
            if raw_text:
                parsed_data = parse_resume(raw_text)
            else:
                parsed_data = None

        except Exception as exc:
            st.markdown(
                f'<div class="alert-error">⚠ Unexpected error while processing: {exc}</div>',
                unsafe_allow_html=True,
            )
            return
        finally:
            # Always clean up the temp file
            if os.path.exists(tmp_path):
                os.remove(tmp_path)

    # ── Handle extraction-level errors ───────
    if extract_error:
        st.markdown(
            f'<div class="alert-error">⚠ {extract_error}</div>',
            unsafe_allow_html=True,
        )
        return

    if not parsed_data:
        st.markdown(
            '<div class="alert-error">⚠ Could not extract any readable text from this PDF. '
            "Try a text-based PDF rather than a scanned image.</div>",
            unsafe_allow_html=True,
        )
        return

    # ── Success banner ────────────────────────
    st.markdown(
        '<div class="alert-success">✓ Résumé parsed successfully.</div>',
        unsafe_allow_html=True,
    )

    # ── Results layout: two columns ──────────
    st.markdown(
        '<p class="section-label">Extracted Information</p>',
        unsafe_allow_html=True,
    )

    col1, col2 = st.columns(2, gap="medium")

    with col1:
        render_card("Full Name", parsed_data.get("name", ""))
        render_card("Email Address", parsed_data.get("email", ""))
        render_card("Phone Number", parsed_data.get("phone", ""))

    with col2:
        render_skills(parsed_data.get("skills", []))

    # ── Education and Experience (full width) ─
    render_multiline_card(
        "Education",
        parsed_data.get("education", []),
        "edu-block",
    )
    render_multiline_card(
        "Experience",
        parsed_data.get("experience", []),
        "exp-block",
    )

    # ── Raw text expander (debug / QA) ────────
    with st.expander("View raw extracted text"):
        st.text_area(
            "Raw PDF text",
            value=raw_text,
            height=300,
            disabled=True,
        )


# ─────────────────────────────────────────────
#  ENTRY POINT
# ─────────────────────────────────────────────
if __name__ == "__main__":
    main()

# AI Resume Parser 📄

A beginner-friendly AI-powered web application that parses PDF résumés and extracts structured information using Python, spaCy NLP, and Streamlit.

---

## Features

- Upload any PDF résumé via a drag-and-drop interface
- Extracts **Full Name**, **Email**, **Phone Number**, **Skills**, **Education**, and **Experience**
- 100+ skills in the knowledge base (Python, React, Machine Learning, AWS, and more)
- Graceful error handling for invalid, empty, or corrupted PDFs
- Clean, modern dark-themed UI with no external dependencies

---

## Project Structure

```
ai_resume_parser/
│
├── app.py                  ← Streamlit entry point (UI + orchestration)
│
├── utils/
│   ├── __init__.py         ← Makes 'utils' a Python package
│   ├── pdf_extractor.py    ← PDF text extraction (pdfplumber + PyPDF2)
│   ├── resume_parser.py    ← NLP + regex parsing (name, email, phone, skills, …)
│   └── validators.py       ← Upload validation (size, extension, magic bytes)
│
├── requirements.txt        ← Python dependencies
└── README.md               ← This file
```

---

## Step-by-Step Setup on Windows

### Prerequisites

- **Python 3.10 or newer** — download from https://www.python.org/downloads/  
  ✅ During installation, tick **"Add Python to PATH"**

---

### Step 1 — Open Command Prompt

Press `Win + R`, type `cmd`, press Enter.

---

### Step 2 — Navigate to the project folder

```cmd
cd C:\path\to\ai_resume_parser
```

Replace `C:\path\to\ai_resume_parser` with the actual path where you saved the project.

---

### Step 3 — Create a virtual environment (recommended)

```cmd
python -m venv venv
venv\Scripts\activate
```

You will see `(venv)` at the start of the prompt — this means the virtual environment is active.

---

### Step 4 — Install dependencies

```cmd
pip install -r requirements.txt
```

This installs Streamlit, pdfplumber, PyPDF2, and spaCy.

---

### Step 5 — Download the spaCy language model

```cmd
python -m spacy download en_core_web_sm
```

This downloads the small English NLP model (~12 MB) used for name recognition.

---

### Step 6 — Run the application

```cmd
streamlit run app.py
```

Streamlit will print something like:

```
Local URL:  http://localhost:8501
Network URL: http://192.168.x.x:8501
```

Open **http://localhost:8501** in your browser (Chrome or Edge recommended).

---

## How to Use

1. Click **Browse files** (or drag and drop) to upload a PDF résumé.
2. The app validates the file, extracts text, and runs the parser automatically.
3. Extracted details appear in structured cards below the upload area.
4. Expand **"View raw extracted text"** to inspect what the PDF reader captured.

---

## Testing with a Sample Résumé

You can create a quick test PDF:

1. Open Microsoft Word or Google Docs.
2. Paste the following content:

```
Jane Smith
jane.smith@email.com | +91 98765 43210

Education
Bachelor of Technology in Computer Science
XYZ University, 2020–2024

Experience
Software Engineer Intern — ABC Corp (June 2023 – Aug 2023)
  - Built REST APIs using Python and Flask
  - Wrote unit tests with pytest

Skills
Python, Django, Flask, React, SQL, PostgreSQL, Git, Docker, AWS, Machine Learning
```

3. Export as PDF (File → Save As → PDF).
4. Upload to the app.

---

## Error Handling

| Situation | How the app responds |
|---|---|
| Non-PDF file uploaded | Shows an error — PDF extension required |
| File is 0 bytes | Shows "empty file" error |
| File > 10 MB | Shows "file too large" error |
| Magic bytes mismatch | Shows "not a valid PDF" error |
| Scanned / image PDF | Shows "no text found" with guidance |
| Password-protected PDF | Shows "PDF is encrypted" error |
| Field not found | Shows "Not found" in the relevant card |

---

## Troubleshooting

**`streamlit: command not found`**  
→ Make sure the virtual environment is active: `venv\Scripts\activate`

**`OSError: [E050] Can't find model 'en_core_web_sm'`**  
→ Run: `python -m spacy download en_core_web_sm`

**`ModuleNotFoundError: No module named 'pdfplumber'`**  
→ Run: `pip install -r requirements.txt`

**Blank page or "cannot extract text"**  
→ The PDF may be image-based (scanned). Use a text-based PDF instead.

---

## Technology Stack

| Layer | Library | Purpose |
|---|---|---|
| Web UI | Streamlit | Interactive web interface |
| PDF (primary) | pdfplumber | Layout-aware text extraction |
| PDF (fallback) | PyPDF2 | Backup extraction engine |
| NLP | spaCy | Named Entity Recognition (names) |
| Pattern matching | re (stdlib) | Email, phone, skills detection |

---

## Submitted for

**ApexPlanet AI Internship Program — Task 1: Foundation & Environment Setup**

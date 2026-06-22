# 🔒 Sensitive Data Detection Assistant

> An AI-powered security and compliance platform that scans documents for sensitive personal and financial information, classifies risk, and generates compliance reports — all inside a beautiful glassmorphism UI built with Streamlit.

---

## 📋 Table of Contents

- [Live Demo](#-live-demo)
- [Setup Instructions](#-setup-instructions)
- [Architecture Overview](#-architecture-overview)
- [AI / ML Approach](#-ai--ml-approach)
- [Challenges Faced](#-challenges-faced)
- [Future Improvements](#-future-improvements)

---

## 🌐 Live Demo

> **Deployment Link:** `[Add your deployment link here — e.g. https://your-app.streamlit.app]`

To deploy your own instance for free:
1. Push all project files to a GitHub repository
2. Go to [streamlit.io/cloud](https://streamlit.io/cloud) and sign in with GitHub
3. Click **New app** → select your repo → set **Main file path** to `app.py` → click **Deploy**
4. Your live link will be ready in under a minute

---

## ⚙️ Setup Instructions

### Prerequisites

- Python 3.8 or higher
- pip

### Step 1 — Clone or download the project

```bash
git clone https://github.com/your-username/sensitive-data-assistant.git
cd sensitive-data-assistant
```

Or simply download and unzip the project folder.

### Step 2 — Install dependencies

```bash
pip install streamlit PyPDF2 pandas
```

### Step 3 — Run the app

```bash
streamlit run app.py
```

The app opens automatically at `http://localhost:8501` in your browser.

### Project structure

```
sensitive-data-assistant/
│
├── app.py               # Main Streamlit app — UI, layout, page flow
├── extractor.py         # Reads text out of PDF, TXT, and CSV files
├── detector.py          # Regex engine that finds sensitive data
├── risk_classifier.py   # Scores detections and returns a risk level
├── ai_helper.py         # Generates compliance summaries and Q&A answers
└── README.md
```

---

## 🏗️ Architecture Overview

The app is built as a simple linear pipeline. Each uploaded document flows through four independent modules before anything is shown on screen.

```
User uploads file (PDF / TXT / CSV)
        │
        ▼
┌─────────────────┐
│   extractor.py  │  Reads the raw file and returns plain text
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   detector.py   │  Scans text with regex patterns → returns a
│                 │  dict of { category: [matched values] }
└────────┬────────┘
         │
         ▼
┌──────────────────────┐
│  risk_classifier.py  │  Counts high/medium-risk detections
│                      │  → returns "High Risk / Medium Risk / Low Risk"
└──────────┬───────────┘
           │
           ▼
┌─────────────────┐
│   ai_helper.py  │  Generates a compliance summary + answers
│                 │  user questions about the document
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│     app.py      │  Streamlit UI renders everything inside
│                 │  glassmorphism cards with custom CSS
└─────────────────┘
```

### What each file does

| File | Role |
|---|---|
| `app.py` | Orchestrates the entire UI. Calls all modules in order and renders results inside Aurora Luxe glassmorphism cards. |
| `extractor.py` | Uses `PyPDF2` for PDFs, Python's built-in decode for TXT, and `pandas` for CSV. Returns a single plain-text string regardless of format. |
| `detector.py` | Seven regex patterns covering Emails, Phone Numbers, PAN, Aadhaar, Credit Cards, Employee IDs, and API Keys. Returns a structured dict so other modules can count and display matches correctly. |
| `risk_classifier.py` | Simple scoring rule: any PAN, Aadhaar, or Credit Card match → High Risk. More than two Emails or Phone numbers → Medium Risk. Otherwise → Low Risk. |
| `ai_helper.py` | Rule-based engine (no external API required). Generates a structured compliance report and answers keyword-matched questions about the document. |

---

## 🤖 AI / ML Approach

This project uses a **rule-based NLP pipeline** — no model training or external AI API calls are required. Here is how intelligence is applied at each step:

### 1. Pattern-based Named Entity Recognition (detector.py)

Seven hand-crafted regular expressions act as domain-specific NER rules for Indian personal and financial data:

| Category | Pattern logic |
|---|---|
| Emails | Standard RFC-style email pattern |
| Phone Numbers | Indian mobile numbers starting with 6–9, exactly 10 digits |
| PAN Numbers | Indian tax ID format — 5 letters, 4 digits, 1 letter |
| Aadhaar Numbers | 12-digit number in `XXXX XXXX XXXX` format |
| Credit Cards | 16-digit number with optional spaces or dashes |
| Employee IDs | `EMP` prefix followed by digits |
| API Keys | Key-value pair starting with `api_key` or `api-key` |

### 2. Conflict resolution (Credit Card vs Aadhaar)

A credit card written with spaces (e.g. `4111 1111 1111 1111`) contains a 12-digit substring that accidentally matches the Aadhaar pattern (`XXXX XXXX XXXX`). The detector solves this by running credit card detection first, then masking every matched card span with `#` characters before the Aadhaar pattern runs — so the same digits can never be claimed by two categories.

### 3. Risk scoring (risk_classifier.py)

A deterministic scoring model assigns severity weights:

- **High weight** — PAN, Aadhaar, Credit Cards (government / financial identity)
- **Medium weight** — Emails, Phone Numbers (contact identity)
- Any High-weight match → `High Risk`
- More than 2 Medium-weight matches → `Medium Risk`
- Everything else → `Low Risk`

### 4. Compliance Q&A (ai_helper.py)

A keyword-matching engine maps question words (`length`, `email`, `phone`, `risk`) to templated answers. This keeps the app fully offline with zero API cost, and is designed to be swapped out for a real LLM call (e.g. Claude or GPT) with no changes to any other file.

---

## 🚧 Challenges Faced

### 1. Aadhaar vs Credit Card regex overlap
The first 12 digits of a space-separated 16-digit credit card number are a valid Aadhaar match. This caused the same value to appear under both categories simultaneously. Solved by detecting credit cards first and masking matched spans before running the Aadhaar pattern.

### 2. Streamlit treating indented HTML as code blocks
Streamlit's `st.markdown()` follows standard Markdown rules — any block indented by 4+ spaces is rendered as a `<pre>` code block rather than HTML. Multi-line f-strings with natural Python indentation were being treated as code, causing raw tags to appear on screen. Solved by building all HTML as single-line concatenated strings with no leading whitespace.

### 3. Streamlit's isolation of `st.markdown()` calls
Streamlit renders each `st.markdown()` call as a completely separate DOM element. An attempt to open a `<div>` in one call and close it in another resulted in a stray empty box appearing above the intended content (visible as a second ghost card in the Q&A section). Solved by ensuring every HTML string is self-contained and fully closed within a single call.

### 4. `detect_sensitive_data()` returning a string instead of a dict
The original `detector.py` returned a formatted plain-text string. The updated `app.py` expected a structured dict to iterate over. This mismatch caused an `AttributeError: 'str' object has no attribute 'items'` at runtime. Solved by refactoring `detector.py` to always return `{ category: [matches] }`.

### 5. Compliance summary structure
The raw text returned by `generate_compliance_summary()` mixes headings and bullet points separated by blank lines. Splitting naively on blank lines grouped headings and bullets into the wrong blocks. Solved by walking the text line-by-line — non-bullet lines open a new section, bullet lines (`•`) are appended to the most recent section.

---

## 🚀 Future Improvements

### Short term

- **Real LLM integration** — Replace the keyword-matching `answer_question()` with a Claude or GPT API call, passing the document text as context, to give accurate natural-language answers to any question.
- **Masking / redaction mode** — Add a toggle that replaces detected sensitive values in the Document Preview with `████` so the original document can be safely shared on screen.
- **Downloadable redacted report** — Let users download a PDF or TXT version of the document with all sensitive data masked.

### Medium term

- **Confidence scores** — Attach a match confidence percentage to each detection (e.g. a 12-digit number without spaces is less certain to be an Aadhaar than one with the `XXXX XXXX XXXX` format).
- **Audit log** — Keep a timestamped history of every scan performed, stored locally or in a database, for compliance trail purposes.
- **Multi-language support** — Extend detection patterns to cover international formats (SSN, passport numbers, IBAN, UK NIN, etc.).
- **Batch upload** — Allow multiple files to be uploaded and scanned at once, with a combined risk summary across all documents.

### Long term

- **ML-based entity recognition** — Train or fine-tune a spaCy / Hugging Face NER model on Indian PII data to catch sensitive information that doesn't follow a strict pattern (e.g. names, addresses, organisation names written in free text).
- **DPDP / GDPR compliance mapping** — Automatically flag which detected data types fall under India's Digital Personal Data Protection Act or GDPR, and cite the relevant regulation in the compliance report.
- **Role-based access control** — Add authentication so only authorised users can view scan results, with different permission levels for viewers vs admins.

---

## 🛠️ Built With

- [Streamlit](https://streamlit.io) — UI framework
- [PyPDF2](https://pypdf2.readthedocs.io) — PDF text extraction
- [pandas](https://pandas.pydata.org) — CSV parsing
- Python `re` — Regex-based sensitive data detection
- Custom CSS (Aurora Luxe glassmorphism theme)

---

*Built with ❤️ as a security and compliance learning project.*

# 🔒 Sensitive Data Detection Assistant

> An AI-powered security and compliance platform that scans documents for sensitive personal and financial information, classifies risk, generates dynamic compliance reports, and answers natural-language questions — all inside a polished glassmorphism UI built with Streamlit.

---

## 📋 Table of Contents

- [Live Demo](#-live-demo)
- [Setup Instructions](#-setup-instructions)
- [Project Structure](#-project-structure)
- [Architecture Overview](#-architecture-overview)
- [AI / ML Approach](#-ai--ml-approach)
- [Sensitive Data Detection Coverage](#-sensitive-data-detection-coverage)
- [Risk Classification Logic](#-risk-classification-logic)
- [Question Answering Capabilities](#-question-answering-capabilities)
- [Challenges Faced](#-challenges-faced)
- [Future Improvements](#-future-improvements)
- [Built With](#-built-with)

---

## 🌐 Live Demo

| Resource | Link |
|---|---|
| 🚀 Live App | `https://your-app.streamlit.app` ← replace after deploying |
| 💻 GitHub Repo | `https://github.com/your-username/sensitive-data-assistant` ← replace after pushing |
| 🎥 Demo Video | `https://your-video-link-here` ← replace after recording |

> **How to deploy your own instance (free, ~5 minutes):**
> 1. Push all project files to a public GitHub repository
> 2. Go to [share.streamlit.io](https://share.streamlit.io) and sign in with GitHub
> 3. Click **New app** → select your repo → set **Main file path** to `app.py` → click **Deploy**
> 4. Your live URL will be ready in under a minute

---

## ⚙️ Setup Instructions

### Prerequisites

- Python 3.8 or higher
- pip

### Step 1 — Clone the repository

```bash
git clone https://github.com/your-username/sensitive-data-assistant.git
cd sensitive-data-assistant
```

Or download and unzip the project folder directly.

### Step 2 — Install dependencies

```bash
pip install streamlit PyPDF2 pandas
```

### Step 3 — Run the app

```bash
streamlit run app.py
```

The app opens automatically at `http://localhost:8501` in your browser.

### Step 4 — Use the app

1. Click **Browse files** and upload a PDF, TXT, or CSV document
2. The app automatically detects all sensitive data and shows the risk level
3. Click **Generate Compliance Summary** for a detailed security report
4. Type any question about the document in the Q&A box and click **Get Answer**

---

## 📁 Project Structure

```
sensitive-data-assistant/
│
├── app.py               # Main Streamlit app — UI, layout, and page flow
├── extractor.py         # Extracts plain text from PDF, TXT, and CSV files
├── detector.py          # Regex engine — detects 11 categories of sensitive data
├── risk_classifier.py   # Scores detections and returns Low / Medium / High Risk
├── ai_helper.py         # Dynamic compliance reports + natural-language Q&A engine
└── README.md            # This file
```

### What each module does

| File | Responsibility |
|---|---|
| `app.py` | Orchestrates the entire UI. Calls all modules in sequence and renders results inside Aurora Luxe glassmorphism cards with custom CSS. |
| `extractor.py` | Uses `PyPDF2` for PDFs, Python's built-in `decode()` for TXT files, and `pandas` for CSVs. Always returns a single plain-text string regardless of format. |
| `detector.py` | Eleven hand-crafted regex patterns for Indian personal and financial data. Uses progressive masking to prevent the same digits matching multiple categories. Returns a structured `{ category: [matches] }` dict. |
| `risk_classifier.py` | Deterministic scoring model. Assigns severity weights to every detected category and returns one of three risk tiers. |
| `ai_helper.py` | Keyword-intent engine with 16 intents. Generates a fully dynamic compliance summary (driven by actual detections) and answers natural-language questions about the document without requiring any external API. |

---

## 🏗️ Architecture Overview

The app is built as a linear pipeline. Every uploaded document flows through four independent modules before anything is displayed on screen.

```
User uploads file (PDF / TXT / CSV)
        │
        ▼
┌──────────────────┐
│  extractor.py    │  Reads the raw file → returns plain text string
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│  detector.py     │  Scans text with 11 regex patterns
│                  │  → returns { category: [matched values] }
└────────┬─────────┘
         │
         ▼
┌────────────────────────┐
│  risk_classifier.py    │  Weighs high / medium risk category counts
│                        │  → returns "High Risk / Medium Risk / Low Risk"
└──────────┬─────────────┘
           │
           ▼
┌──────────────────┐
│  ai_helper.py    │  Generates dynamic compliance report
│                  │  + answers keyword-matched Q&A questions
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│  app.py          │  Streamlit UI renders all results inside
│                  │  glassmorphism cards with custom Aurora Luxe CSS
└──────────────────┘
```

### Data flow detail

```
uploaded_file
    → extract_text()           # extractor.py   → str
    → detect_sensitive_data()  # detector.py    → dict[str, list]
    → classify_risk()          # risk_classifier.py → str
    → generate_compliance_summary()  # ai_helper.py → str
    → answer_question()        # ai_helper.py   → str
```

---

## 🤖 AI / ML Approach

This project uses a **rule-based NLP pipeline** — no model training or external AI API calls are required. Intelligence is applied at four distinct stages:

### 1. Pattern-based Named Entity Recognition — `detector.py`

Eleven domain-specific regular expressions act as hand-crafted NER rules, tuned for Indian personal and financial data formats:

| Category | Pattern Logic | Risk Weight |
|---|---|---|
| Emails | RFC-style pattern — local part + `@` + domain | Medium |
| Phone Numbers | Indian mobiles only — must start with 6–9, exactly 10 digits | Medium |
| PAN Numbers | Indian tax ID — 5 uppercase letters, 4 digits, 1 uppercase letter | **High** |
| Credit Cards | 16-digit number with optional spaces or dashes between groups of 4 | **High** |
| Bank Account Numbers | 9–18 consecutive digits (masked before Aadhaar scan) | **High** |
| IFSC Codes | 4 uppercase letters + `0` + 6 alphanumeric characters | **High** |
| Aadhaar Numbers | 12-digit number in `XXXX XXXX XXXX` format only | **High** |
| Employee IDs | `EMP` prefix followed by one or more digits | Medium |
| API Keys | Key-value pair — `api_key:`, `api-key=` etc. (case-insensitive) | **High** |
| Passwords | `password=`, `passwd:`, `secret=`, `pwd:` etc. (case-insensitive) | **High** |
| Confidential Markers | Keywords: `confidential`, `top secret`, `proprietary`, `restricted`, `internal only`, `do not distribute` | Medium |

### 2. Conflict resolution via progressive masking — `detector.py`

Two detection categories produce overlapping digit sequences:

- A credit card written with spaces (e.g. `4111 1111 1111 1111`) contains a 12-digit substring that is a valid Aadhaar match (`XXXX XXXX XXXX`)
- A raw bank account number (9–18 digits) can also overlap with Aadhaar format

**Solution:** Detection runs in a fixed order. After each masking category fires, every matched span is replaced with `#` characters before the next pattern runs. This means the same digits can never be claimed by two different categories simultaneously.

```
Text:  "Card: 4111 1111 1111 1111"
After Credit Card mask:  "Card: ##################"
Aadhaar pattern sees:    no 12-digit spaced sequence → no false match ✓
```

### 3. Deterministic risk scoring — `risk_classifier.py`

A scoring model assigns severity weights to every detected category:

```
High-risk categories (any match → High Risk):
  PAN Numbers, Aadhaar Numbers, Credit Cards,
  Bank Account Numbers, IFSC Codes, API Keys, Passwords

Medium-risk categories (>2 matches → Medium Risk):
  Emails, Phone Numbers, Employee IDs, Confidential Markers

Decision logic:
  high_risk_count > 0  → "High Risk"
  medium_risk_count > 2 → "Medium Risk"
  else                  → "Low Risk"
```

### 4. Intent-based Q&A engine — `ai_helper.py`

A keyword-matching NLP engine maps question text to one of **16 intents** using synonym expansion, rather than a brittle if/elif chain over exact strings.

**How it works:**
1. The user's question is lowercased and punctuation is stripped
2. Every intent's phrase list is checked — the longest matching phrase wins (longer = more confident)
3. The matched intent dispatches to a handler that queries the live detections dict

**Intent coverage:**

| Intent | Example trigger phrases |
|---|---|
| `email` | "email", "gmail", "mail address", "contact mail" |
| `phone` | "phone", "mobile", "contact number", "cell number" |
| `pan` | "pan", "pan card", "income tax id" |
| `aadhaar` | "aadhaar", "aadhar", "uid" |
| `credit_card` | "credit card", "debit card", "card number" |
| `bank` | "bank", "account number", "ifsc", "bank details" |
| `password` | "password", "passwd", "secret", "credentials" |
| `confidential` | "confidential", "restricted", "proprietary" |
| `employee_id` | "employee id", "emp id", "staff id" |
| `api_key` | "api key", "token", "secret key" |
| `risk` | "risk", "how risky", "danger", "threat level", "is it safe" |
| `compliance_risk` | "compliance risk", "regulatory", "gdpr", "dpdp", "what risks are identified" |
| `list_sensitive` | "what sensitive data", "what was detected", "which data types" |
| `count_sensitive` | "how many sensitive", "total sensitive", "number of detections" |
| `summary` | "summary", "summarize", "overview", "what is this document about" |
| `length` | "length", "word count", "how many words", "how many pages" |

### 5. Dynamic compliance report generation — `ai_helper.py`

The compliance summary is generated from live detections — not a hardcoded template. Each of the three report sections adapts to what was actually found:

- **Compliance Observations** — one bullet per detected category with exact counts
- **Security Risks** — only risks relevant to what was found (e.g. DPDP Act cited only if PAN/Aadhaar detected)
- **Remediation Steps** — only steps appropriate to the detected data types (e.g. "rotate credentials" only if API keys or passwords were found)

---

## 🔍 Sensitive Data Detection Coverage

All nine sensitive data types required by the specification are covered:

| Requirement | Detected As | Status |
|---|---|---|
| Aadhaar Numbers | `Aadhaar Numbers` | ✅ |
| PAN Numbers | `PAN Numbers` | ✅ |
| Email Addresses | `Emails` | ✅ |
| Phone Numbers | `Phone Numbers` | ✅ |
| Credit Card Numbers | `Credit Cards` | ✅ |
| Bank Details | `Bank Account Numbers` + `IFSC Codes` | ✅ |
| API Keys / Passwords | `API Keys` + `Passwords` | ✅ |
| Employee IDs | `Employee IDs` | ✅ |
| Confidential Business Information | `Confidential Markers` | ✅ |

---

## ⚠️ Risk Classification Logic

| Risk Level | Trigger Condition | Categories Involved |
|---|---|---|
| 🔴 High Risk | Any high-risk item detected | PAN, Aadhaar, Credit Cards, Bank Account Numbers, IFSC Codes, API Keys, Passwords |
| 🟡 Medium Risk | More than 2 medium-risk items detected (no high-risk) | Emails, Phone Numbers, Employee IDs, Confidential Markers |
| 🟢 Low Risk | Fewer than 3 medium-risk items, no high-risk | — |

---

## ❓ Question Answering Capabilities

The Q&A engine handles all four questions specified in the requirements, plus many more:

| Required Question | Handled By Intent |
|---|---|
| "What sensitive data exists in the document?" | `list_sensitive` — returns a full category breakdown |
| "How many email addresses are present?" | `email` — returns exact count with an example |
| "Summarize this document." | `summary` — returns total detections, categories, and risk level |
| "What compliance risks are identified?" | `compliance_risk` — returns risk tier, all detected categories, and applicable regulation (DPDP Act / GDPR) |

The engine also handles questions about individual data types (PAN, Aadhaar, bank, passwords, employee IDs, API keys, confidential markers), document length, danger/safety phrasing, and total detection counts — across many phrasings each.

---

## 🚧 Challenges Faced

### 1. Aadhaar vs Credit Card regex overlap
The first 12 digits of a space-separated 16-digit credit card number (`4111 1111 1111 1111`) are a valid Aadhaar match (`XXXX XXXX XXXX`). This caused the same digits to appear under two categories simultaneously. Solved by running Credit Card detection first, then masking every matched span with `#` characters before the Aadhaar pattern runs — so the same digits can never be claimed by two categories.

### 2. Bank Account Numbers vs Aadhaar overlap
A raw 12-digit bank account number with no spaces is also a potential Aadhaar collision. Solved by extending the same progressive masking approach to `Bank Account Numbers` — bank numbers are detected and masked before Aadhaar detection runs.

### 3. Streamlit treating indented HTML as code blocks
Streamlit's `st.markdown()` follows standard Markdown rules — any block indented by 4+ spaces is rendered as a `<pre>` code block rather than HTML. Multi-line f-strings with natural Python indentation were causing raw HTML tags to appear on screen. Solved by building all HTML as single-line concatenated strings with no leading whitespace.

### 4. Streamlit's isolation of `st.markdown()` calls
Streamlit renders each `st.markdown()` call as a completely separate DOM element. Opening a `<div>` in one call and closing it in another caused a ghost empty card to appear above the intended content. Solved by ensuring every HTML string passed to `st.markdown()` is fully self-contained and closed within a single call.

### 5. `detect_sensitive_data()` type mismatch
An earlier version of `detector.py` returned a formatted plain-text string. When `app.py` was updated to expect a structured dict and iterate with `.items()`, this caused an `AttributeError: 'str' object has no attribute 'items'` at runtime. Solved by refactoring `detector.py` to always return `{ category: [matches] }` and updating all call sites.

### 6. Hardcoded compliance summary
The original `generate_compliance_summary()` returned the same three bullet points regardless of what was detected — making it useless as a real compliance tool. Solved by making every section of the report data-driven: observations list actual counts per category, risks only cite regulations relevant to what was found, and remediation only includes steps applicable to the detected data types.

### 7. Compliance summary parsing
The raw text returned by `generate_compliance_summary()` mixes headings and bullet points. Splitting naively on blank lines grouped headings with the wrong bullets. Solved by walking the text line-by-line — non-bullet lines open a new section object, and lines starting with `•` are appended to the most recent section's item list.

---

## 🚀 Future Improvements

### Short term
- **Real LLM integration** — Replace the keyword Q&A engine with a Gemini or Claude API call, passing the document text and detections as context, to answer any arbitrary question about the document in natural language.
- **Data masking / redaction UI** — Add a toggle in the Document Preview that replaces all detected sensitive values with `████` so the document can be safely shared on screen.
- **Downloadable redacted report** — Let users export a PDF or TXT version of the document with all sensitive data masked.

### Medium term
- **Confidence scores** — Attach a confidence percentage to each detection. For example, a 12-digit Aadhaar in `XXXX XXXX XXXX` format scores higher confidence than a 12-digit bank account number in the same format.
- **Audit logging** — Write a timestamped JSON entry (filename, risk level, detection counts, timestamp) on every scan for compliance trail purposes. Show the last N scans in a sidebar panel.
- **Multi-document support** — Allow multiple files to be uploaded and scanned at once, with a combined risk dashboard across all documents.
- **International format support** — Extend patterns to cover SSN, IBAN, UK NIN, EU passport numbers, and other non-Indian formats.

### Long term
- **ML-based entity recognition** — Train or fine-tune a spaCy / Hugging Face NER model on Indian PII data to catch sensitive information that doesn't follow a strict pattern (names, addresses, organisation names in free text).
- **RAG (Retrieval-Augmented Generation)** — Index the document in a FAISS or ChromaDB vector store and use an LLM to answer questions by retrieving relevant chunks, rather than scanning the full text every time.
- **DPDP / GDPR compliance mapping** — Automatically cite the specific clause of India's Digital Personal Data Protection Act or GDPR that applies to each detected data type.
- **Role-based access control** — Add authentication so only authorised users can view scan results, with different permission levels for viewers and admins.
- **Dockerisation** — Package the app and all dependencies into a Docker image for reproducible one-command deployment anywhere.
- **OCR support** — Integrate Tesseract or AWS Textract to extract text from scanned image-based PDFs that PyPDF2 cannot read.

---

## 🛠️ Built With

| Technology | Purpose |
|---|---|
| [Streamlit](https://streamlit.io) | Web UI framework |
| [PyPDF2](https://pypdf2.readthedocs.io) | PDF text extraction |
| [pandas](https://pandas.pydata.org) | CSV parsing and tabular data handling |
| Python `re` | Regex-based sensitive data detection (11 patterns) |
| Custom CSS | Aurora Luxe glassmorphism theme |

---

## 📄 License

This project is open source and available under the [MIT License](LICENSE).

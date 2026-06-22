import html

import streamlit as st

from extractor import extract_text
from detector import detect_sensitive_data
from risk_classifier import classify_risk
from ai_helper import generate_compliance_summary, answer_question


def parse_compliance_summary(summary_text):
    """
    Walks the plain-text compliance summary line by line. Any non-bullet
    line starts a new heading; lines starting with "•" are collected as
    bullet items under the most recent heading. If the final heading has
    no bullets under it (e.g. "Document Length: ..."), it's returned
    separately as a footer note instead of an empty section.
    """
    sections, footer = [], None

    for raw_line in summary_text.strip().split("\n"):
        line = raw_line.strip()
        if not line:
            continue
        if line.startswith("•"):
            if sections:
                sections[-1]["items"].append(line.lstrip("•").strip())
        else:
            sections.append({"heading": line, "items": []})

    if sections and not sections[-1]["items"]:
        footer = sections.pop()["heading"]

    return sections, footer


def render(html_str):
    """Shortcut for st.markdown(..., unsafe_allow_html=True)."""
    st.markdown(html_str, unsafe_allow_html=True)


def section_title(text):
    render(f"<div class='section-title'>{text}</div>")


def glass_card(inner_html):
    render(f"<div class='glass-card'>{inner_html}</div>")


# =====================================================
# PAGE CONFIG
# =====================================================

st.set_page_config(page_title="Sensitive Data Detection Assistant", layout="wide")

# =====================================================
# AURORA LUXE CSS
# =====================================================

render("""
<style>
.stApp{
background:
radial-gradient(circle at 15% 20%, rgba(126,231,255,0.12), transparent 30%),
radial-gradient(circle at 85% 15%, rgba(182,156,255,0.10), transparent 30%),
radial-gradient(circle at 50% 90%, rgba(0,255,200,0.08), transparent 30%),
#050816;
}
header{ visibility:hidden; }

.main-title{ font-size:54px; font-weight:800; color:white; margin-bottom:10px; }
.sub-title{ color:#BFC9D9; font-size:18px; margin-bottom:30px; }

.section-title{
font-size:40px; font-weight:700;
background:linear-gradient(90deg,#7EE7FF,#B69CFF);
-webkit-background-clip:text; -webkit-text-fill-color:transparent;
margin-top:25px; margin-bottom:15px;
}

.glass-card{
background:rgba(255,255,255,0.05);
backdrop-filter:blur(25px); -webkit-backdrop-filter:blur(25px);
border:1px solid rgba(255,255,255,0.12);
border-radius:24px; padding:25px; margin:10px 0 20px;
box-shadow:0 8px 32px rgba(0,0,0,0.35), inset 0 1px 1px rgba(255,255,255,0.05);
}

.doc-line{
color:#D8DEEA; font-size:15px;
font-family:"SFMono-Regular", Consolas, monospace;
padding:10px 4px; margin:0;
border-bottom:1px solid rgba(255,255,255,0.07);
}
.doc-line:last-child{ border-bottom:none; }

.detect-category{ padding:16px 0; border-bottom:1px solid rgba(255,255,255,0.08); }
.detect-category:first-child{ padding-top:0; }
.detect-category:last-child{ border-bottom:none; padding-bottom:0; }
.detect-category h4{ margin:0 0 10px 0; color:white; font-size:17px; font-weight:700; }
.detect-category ul{ margin:0; padding:0; list-style:none; }
.detect-category li{
color:#AEB9CC; font-size:15px; padding:4px 0;
font-family:"SFMono-Regular", Consolas, monospace;
}

.compliance-section{ padding:14px 0; border-bottom:1px solid rgba(255,255,255,0.08); }
.compliance-section:first-child{ padding-top:0; }
.compliance-section:last-of-type{ border-bottom:none; }
.compliance-section h4{
margin:0 0 8px 0; color:#7EE7FF; font-size:16px; font-weight:700; letter-spacing:0.3px;
}
.compliance-section ul{ margin:0; padding:0; list-style:none; }
.compliance-section li{ color:#D8DEEA; font-size:15px; padding:4px 0 4px 18px; position:relative; }
.compliance-section li:before{ content:"•"; position:absolute; left:0; color:#7EE7FF; }
.compliance-footer{
margin:14px 0 0 0; padding-top:14px;
border-top:1px solid rgba(255,255,255,0.08);
color:#8891A6; font-size:13px; font-style:italic;
}

[data-testid="stFileUploader"]{
background:rgba(255,255,255,0.05); backdrop-filter:blur(25px);
border:1px solid rgba(255,255,255,0.12); border-radius:24px; padding:20px;
}

.stTextArea textarea{
background:rgba(255,255,255,0.05)!important; backdrop-filter:blur(25px)!important;
border:1px solid rgba(255,255,255,0.12)!important; border-radius:20px!important; color:white!important;
}

[data-testid="stTextInput"]{
background:rgba(255,255,255,0.05); backdrop-filter:blur(25px);
border:1px solid rgba(255,255,255,0.12); border-radius:20px; padding:10px;
}
[data-testid="stTextInput"] input{ background:transparent !important; color:white !important; }

.stButton button{
background:linear-gradient(90deg,#7EE7FF,#B69CFF);
color:black; font-weight:700; border:none; border-radius:50px; padding:12px 30px;
}

pre{ color:white !important; font-size:18px !important; }
</style>
""")

# =====================================================
# HEADER
# =====================================================

render("""
<div class='main-title'>🔒 Sensitive Data Detection Assistant</div>
<div class='sub-title'>AI Powered Security & Compliance Platform</div>
""")

# =====================================================
# FILE UPLOADER
# =====================================================

uploaded_file = st.file_uploader("Upload PDF, TXT or CSV", type=["pdf", "txt", "csv"])

# =====================================================
# MAIN APP
# =====================================================

if uploaded_file:

    text = extract_text(uploaded_file)

    # ---------- DOCUMENT PREVIEW ----------
    section_title("📄 Document Preview")
    lines = [line for line in text.splitlines() if line.strip()]
    if lines:
        glass_card("".join(f"<p class='doc-line'>{html.escape(l)}</p>" for l in lines))
    else:
        glass_card("<p class='doc-line'>No content found in document.</p>")

    # ---------- DETECTIONS ----------
    detections = detect_sensitive_data(text)
    section_title("🔍 Sensitive Data Detection")
    found = {c: m for c, m in detections.items() if m}

    if found:
        categories_html = "".join(
            f"<div class='detect-category'><h4>{html.escape(cat)}</h4>"
            f"<ul>{''.join(f'<li>{html.escape(str(m))}</li>' for m in matches)}</ul></div>"
            for cat, matches in found.items()
        )
        glass_card(categories_html)
    else:
        glass_card("<p style='color:#AEB9CC;margin:0;'>No sensitive data detected.</p>")

    # ---------- RISK CLASSIFICATION ----------
    risk = classify_risk(detections)
    risk_color = {"High Risk": "#ff6b6b", "Medium Risk": "#ffd166", "Low Risk": "#7EE7FF"}.get(risk, "#7EE7FF")

    section_title("⚠ Risk Classification")
    glass_card(f"<h2 style='color:{risk_color};margin:0;font-weight:700;'>{risk.upper()}</h2>")

    # ---------- COMPLIANCE SUMMARY ----------
    if st.button("Generate Compliance Summary"):
        sections, footer = parse_compliance_summary(generate_compliance_summary(text, detections))

        section_title("📋 Compliance Summary")
        sections_html = "".join(
            f"<div class='compliance-section'><h4>{html.escape(sec['heading'])}</h4>"
            f"<ul>{''.join(f'<li>{html.escape(i)}</li>' for i in sec['items'])}</ul></div>"
            for sec in sections
        )
        footer_html = f"<p class='compliance-footer'>{html.escape(footer)}</p>" if footer else ""
        glass_card(sections_html + footer_html)

    # ---------- QUESTIONS ----------
    section_title("❓ Ask Questions About Document")
    question = st.text_input("", placeholder="Ask anything about this document...")

    if st.button("Get Answer") and question:
        answer = answer_question(text, question)
        glass_card(
            f"<h4 style='color:#7EE7FF;margin:0 0 8px 0;'>Answer</h4>"
            f"<p style='color:white;font-size:18px;margin:0;'>{html.escape(answer)}</p>"
        )

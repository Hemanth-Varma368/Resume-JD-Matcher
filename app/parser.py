import pdfplumber
from docx import Document
import re

COMMON_HEADERS = ["education", "skills", "projects", "experience", "summary", "certifications"]

def extract_pdf_text(path: str) -> str:
    text = []
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text() or ""
            text.append(page_text)
    return "\n".join(text)

def extract_docx_text(path: str) -> str:
    doc = Document(path)
    full_text = []
    for para in doc.paragraphs:
        full_text.append(para.text)
    return "\n".join(full_text)

def normalize_text(text: str) -> str:
    text = text.replace('\r', '\n')
    text = re.sub(r"\n{2,}", "\n\n", text)
    return text.strip()

def segment_sections(text: str):
    sections = {}
    lines = text.splitlines()
    current = "__root__"
    sections[current] = []
    for line in lines:
        l = line.strip()
        if not l:
            continue
        low = l.lower()
        if any(h in low for h in COMMON_HEADERS):
            current = low
            sections[current] = []
        else:
            sections[current].append(l)
    for k in sections:
        sections[k] = "\n".join(sections[k])
    return sections

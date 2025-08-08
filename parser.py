import fitz  # PyMuPDF

def extract_text_from_pdf(file_path):
    doc = fitz.open(file_path)
    text = ""
    for page in doc:
        text += page.get_text()
    return text

import re

def extract_candidate_name(resume_text):
    # Basic regex-based name extractor (you can enhance this)
    lines = resume_text.split("\n")
    for line in lines:
        line = line.strip()
        if line and re.match(r'^[A-Z][a-z]+(?:\s[A-Z][a-z]+)+$', line):
            return line
    return "Unknown Candidate"

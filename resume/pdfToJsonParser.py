import fitz
import docx
import json
import re
import requests


# =========================
# EXTRACT TEXT
# =========================

def extract_text_from_pdf(file_path):
    doc = fitz.open(file_path)
    return "\n".join(page.get_text("text") for page in doc)


def extract_text_from_docx(file_path):
    doc = docx.Document(file_path)
    return "\n".join(p.text for p in doc.paragraphs)


def extract_text(file_path):
    if file_path.endswith(".pdf"):
        return extract_text_from_pdf(file_path)
    elif file_path.endswith(".docx"):
        return extract_text_from_docx(file_path)
    else:
        raise ValueError("Unsupported file format. Please upload a PDF or DOCX file.")


# =========================
# CLEAN TEXT
# =========================

def clean_text(text):
    text = re.sub(r"\r", "\n", text)
    text = re.sub(r"\n+", "\n", text)
    text = re.sub(r"[ \t]+", " ", text)
    return text.strip()


# =========================
# OLLAMA CALL
# =========================

def extract_with_langgraph(text):
    prompt = f"""
You are a resume parser.

Extract structured JSON from the resume below.

Return ONLY valid JSON. No explanations. No markdown.

JSON format:
{{
  "name": "",
  "email": "",
  "phone": "",
  "summary": "",
  "skills": [],
  "education": [],
  "experience": [],
  "projects": [],
  "certifications": [],
  "publications": [],
  "awards": []
}}

Rules:
- If field is not present, use "" or []
- Do NOT hallucinate information
- Keep bullet points as arrays
- Be accurate

RESUME:
{text}
"""

    response = requests.post(
        "http://localhost:11434/api/generate",
        json={
            "model": "phi3",
            "prompt": prompt,
            "stream": False,
        },
        timeout=120,
    )

    response.raise_for_status()
    result = response.json().get("response", "").strip()

    try:
        return json.loads(result)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", result, re.DOTALL)
        if match:
            return json.loads(match.group(0))
        raise ValueError(f"Model did not return valid JSON. Output was: {result}")


# =========================
# SAVE OUTPUT
# =========================

def save_output(raw_text, parsed_json):
    with open("resume_output.json", "w", encoding="utf-8") as f:
        json.dump(
            {
                "raw_text": raw_text,
                "parsed_data": parsed_json,
            },
            f,
            indent=2,
            ensure_ascii=False,
        )


# =========================
# MAIN
# =========================

def main():
    file_path = "Resume.pdf"

    print("Extracting text...")
    raw_text = extract_text(file_path)

    print("Cleaning text...")
    cleaned_text = clean_text(raw_text)

    print("Sending to Ollama...")
    parsed = extract_with_langgraph(cleaned_text)

    print("\nFINAL JSON:\n")
    print(json.dumps(parsed, indent=2, ensure_ascii=False))

    save_output(cleaned_text, parsed)


if __name__ == "__main__":
    main()
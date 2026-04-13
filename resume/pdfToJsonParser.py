import fitz
import docx
import json
import re
import requests

# EXTRACT TEXT

def extract_text_from_pdf(file_path):
    doc = fitz.open(file_path)
    text = ""

    for page in doc:
        text += page.get_text("text") + "\n"

    return text


def extract_text_from_docx(file_path):
    doc = docx.Document(file_path)
    return "\n".join([p.text for p in doc.paragraphs])


def extract_text(file_path):
    if file_path.endswith(".pdf"):
        return extract_text_from_pdf(file_path)
    elif file_path.endswith(".docx"):
        return extract_text_from_docx(file_path)
    else:
        raise ValueError("Unsupported file format")



# CLEAN TEXT

def clean_text(text):
    text = re.sub(r'\r', '\n', text)
    text = re.sub(r'\n+', '\n', text)
    text = re.sub(r'[ \t]+', ' ', text)
    return text.strip()



# OLLAMA (PHI-3 CALL)


def extract_with_ollama(text):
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
- If field not present, use "" or []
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
            "stream": False
        }
    )

    result = response.json()["response"]

    # Try to safely parse JSON
    try:
        return json.loads(result)
    except json.JSONDecodeError:
        # fallback: extract JSON block if model adds text
        match = re.search(r"\{.*\}", result, re.DOTALL)
        if match:
            return json.loads(match.group(0))
        else:
            raise ValueError("Model did not return valid JSON")


# =========================
# STEP 4: SAVE OUTPUT
# =========================

def save_output(raw_text, parsed_json, filename="resume_output.json"):
    output = {
        "raw_text": raw_text,
        "parsed_data": parsed_json
    }

    with open(filename, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2, ensure_ascii=False)

    print(f"Saved output to {filename}")


# =========================
# MAIN
# =========================

if __name__ == "__main__":
    file_path = "resume.pdf"  # change this

    print("Extracting text...")
    raw_text = extract_text(file_path)

    print("Cleaning text...")
    cleaned_text = clean_text(raw_text)

    print("Sending to Phi-3 (Ollama)...")
    parsed_data = extract_with_ollama(cleaned_text)

    print("\nParsed JSON:\n")
    print(json.dumps(parsed_data, indent=2, ensure_ascii=False))

    save_output(cleaned_text, parsed_data)
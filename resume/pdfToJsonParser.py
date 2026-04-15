import fitz
import docx
import json
import re
import asyncio

from langgraph_sdk import get_client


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
        raise ValueError("Unsupported file format")


# =========================
# CLEAN TEXT
# =========================

def clean_text(text):
    text = re.sub(r'\r', '\n', text)
    text = re.sub(r'\n+', '\n', text)
    text = re.sub(r'[ \t]+', ' ', text)
    return text.strip()


# =========================
# LANGGRAPH CALL
# =========================

async def extract_with_langgraph(text):

    client = get_client(
        url="http://127.0.0.1:2024",
        api_key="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"
    )

    assistants = await client.assistants.search()

    agent = assistants[0]

    thread = await client.threads.create()

    result = await client.runs.wait(
        thread["thread_id"],
        agent["assistant_id"],
        input={
        }
    )

    print("\nRAW RESULT:\n", result)

    output = result.get("json_output") or result.get("user_message")

    if isinstance(output, str):
        try:
            return json.loads(output)
        except:
            match = re.search(r"\{.*\}", output, re.DOTALL)
            if match:
                return json.loads(match.group(0))
            raise ValueError(output)

    return output


# =========================
# SAVE OUTPUT
# =========================

def save_output(raw_text, parsed_json):
    with open("resume_output.json", "w", encoding="utf-8") as f:
        json.dump({
            "raw_text": raw_text,
            "parsed_data": parsed_json
        }, f, indent=2, ensure_ascii=False)


# =========================
# MAIN
# =========================

async def main():
    file_path = "Resume.pdf"

    print("Extracting text...")
    raw_text = extract_text(file_path)

    print("Cleaning text...")
    cleaned_text = clean_text(raw_text)

    print("Sending to LangGraph...")
    parsed = await extract_with_langgraph(cleaned_text)

    print("\nFINAL JSON:\n")
    print(json.dumps(parsed, indent=2, ensure_ascii=False))

    save_output(cleaned_text, parsed)


if __name__ == "__main__":
    asyncio.run(main())
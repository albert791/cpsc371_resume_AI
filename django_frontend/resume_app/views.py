import os
import sys
import uuid
import json
import tempfile
import asyncio
import markdown
from django.utils.safestring import mark_safe

from django.conf import settings
from django.contrib import messages
from django.shortcuts import redirect, render
from django.http import FileResponse, Http404
from asgiref.sync import async_to_sync, sync_to_async
from langgraph_sdk import get_client


# Make backend folders importable
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(CURRENT_DIR, "../.."))

if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from .forms import ChatForm, ResumeGenerationForm
from .pdf_utils import markdown_to_pdf_file
from resume.pdfToJsonParser import extract_text, clean_text, extract_with_langgraph
from resume.generator import generate_resume


def home(request):
    return render(request, "resume_app/home.html")


def generate_resume_view(request):
    if request.method == "POST":
        form = ResumeGenerationForm(request.POST, request.FILES)

        if form.is_valid():
            uploaded_file = form.cleaned_data["uploaded_resume"]
            job_description = form.cleaned_data["job_description"]

            upload_dir = os.path.join(settings.BASE_DIR, "uploads")
            os.makedirs(upload_dir, exist_ok=True)

            filename = f"{uuid.uuid4()}_{uploaded_file.name}"
            file_path = os.path.join(upload_dir, filename)

            with open(file_path, "wb+") as f:
                for chunk in uploaded_file.chunks():
                    f.write(chunk)

            try:
                # Step 1: Extract and clean resume text
                raw_text = extract_text(file_path)
                cleaned_text = clean_text(raw_text)

                # Step 2: Parse resume into structured JSON
                #profile = extract_with_langgraph(cleaned_text)

                profile = """

{
  "name": "Mayank Chawda",
  "email": "mayankchawda2004@gmail.com",
  "phone": "(647)-838-9376",
  "summary": "Friendly and dependable university student with experience in retail sales, customer service as a Sales Associate at House of Knives since August 2025 and previously line cook at Montana’s BB&B from September 2024 – May 2025. Skilled in creating positive shopping experiences, maintaining clean environments, collaborating with team members to meet sales goals.",
  "skills": [
    "Customer Service & Customer Engagement",
    "Cash Handling & POS Systems",
    "Teamwork & Communication",
    "Time Management & Organization",
    "Stocking & Inventory Management",
    "Computer Literacy (Excel, Word)"
  ],
  "education": [
    {
      "degree": "BSc. Computer Science",
      "institution": "University of Northern British Columbia",
      "graduation_date": "December 2026"
    }
  ],
  "experience": [
    {
      "company": "House Of Knives",
      "position": "Sales Associate",
      "start_date": "August 2025",
      "end_date": "Present",
      "description": "- Assisted customers in selecting products by understanding their needs and recommending suitable options. \n - Maintained accurate sales transactions and inventory records using POS system.\n - Ensured the store remained clean, organized, and visually appealing for customers.\n - Collaborated with team members to meet daily sales goals and support overall store operations."
    },
    {
      "company": "Montana’s BB&B",
      "position": "Line Cook",
      "start_date": "September 2024",
      "end_date": "May 2025",
      "description": "- Worked as a line cook in a fast-paced kitchen environment, preparing and plating dishes efficiently while maintaining high food quality and consistency.\n - Collaborated with kitchen staff to manage orders, maintain cleanliness, and ensure smooth kitchen operations during peak hours.\n - Followed food safety and sanitation standards, including proper food handling, storage, and kitchen hygiene practices."
    }
  ],
  "projects": [],
  "certifications": [],
  "publications": [],
  "awards": []
}"""

                # Step 3: Save parsed profile where graph can read it
                # resume_input_path = os.path.join(settings.BASE_DIR, "resume_input.json")
                # with open(resume_input_path, "w", encoding="utf-8") as f:
                #     json.dump(profile, f, indent=2, ensure_ascii=False)

                # Step 4: Prepare job input
                job = {
                    "title": "Target Role",
                    "description": job_description,
                }

                # Step 5: Generate tailored resume using LangGraph-backed generator
                generated_resume = asyncio.run(generate_resume(job, cleaned_text))

                request.session["generated_resume"] = generated_resume
                request.session["uploaded_resume_name"] = uploaded_file.name
                request.session["uploaded_resume_saved_path"] = file_path

                # messages.success(request, "Resume generated successfully.")
                return redirect("preview_resume")

            except Exception as e:
                print("ERROR:", str(e))
                messages.error(request, f"Error: {str(e)}")

        else:
            messages.error(request, "Invalid form input.")

    else:
        form = ResumeGenerationForm()

    return render(request, "resume_app/generate_resume.html", {"form": form})


def preview_resume(request):
    raw_resume = request.session.get("generated_resume", "")

    html_resume = markdown.markdown(
        raw_resume,
        extensions=["extra", "tables", "fenced_code"]
    )

    return render(
        request,
        "resume_app/preview_resume.html",
        {
            "generated_resume": mark_safe(html_resume),
        },
    )


def download_resume_pdf(request):
    generated_resume = request.session.get("generated_resume", "").strip()

    if not generated_resume:
        raise Http404("No generated resume available.")

    temp_dir = tempfile.gettempdir()
    pdf_path = os.path.join(temp_dir, "generated_resume.pdf")

    markdown_to_pdf_file(generated_resume, pdf_path)

    return FileResponse(
        open(pdf_path, "rb"),
        as_attachment=True,
        filename="generated_resume.pdf",
        content_type="application/pdf",
    )


async def chatbot(request):
    reply = None

    if request.method == "POST":
        form = ChatForm(request.POST)
        if form.is_valid():
            client = get_client( 
                url="http://127.0.0.1:2024",
                api_key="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"
            )


            assistants = await client.assistants.search()

            # We auto-create an assistant for each graph you register in config.
            agent = assistants[0]

            # Start a new thread
            thread = await client.threads.create()

            # Start a streaming run
            
            result = await client.runs.wait(thread['thread_id'], agent['assistant_id'], input={"user_message": form.cleaned_data.get("message")})
            # print(result)

            output = result.get("user_message", "").get("content", "")
        
            raw_reply = result.get("user_message", "").get("content", "")
            reply = markdown.markdown(raw_reply, extensions=["fenced_code", "tables"])
    else:
        form = ChatForm()

    return render(request, "resume_app/chatbot.html", {"form": form, "reply": reply})
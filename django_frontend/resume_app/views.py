import os
import sys
import uuid
import json
import tempfile

from django.conf import settings
from django.contrib import messages
from django.shortcuts import redirect, render
from django.http import FileResponse, Http404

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
                profile = extract_with_langgraph(cleaned_text)

                # Step 3: Save parsed profile where graph can read it
                resume_input_path = os.path.join(settings.BASE_DIR, "resume_input.json")
                with open(resume_input_path, "w", encoding="utf-8") as f:
                    json.dump(profile, f, indent=2, ensure_ascii=False)

                # Step 4: Prepare job input
                job = {
                    "title": "Target Role",
                    "description": job_description,
                }

                # Step 5: Generate tailored resume using LangGraph-backed generator
                generated_resume = generate_resume(job, profile)

                request.session["generated_resume"] = generated_resume
                request.session["uploaded_resume_name"] = uploaded_file.name
                request.session["uploaded_resume_saved_path"] = file_path

                messages.success(request, "Resume generated successfully.")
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
    return render(
        request,
        "resume_app/preview_resume.html",
        {
            "generated_resume": request.session.get("generated_resume", ""),
            "uploaded_resume_name": request.session.get("uploaded_resume_name", ""),
            "uploaded_resume_saved_path": request.session.get("uploaded_resume_saved_path", ""),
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


def chatbot(request):
    reply = None

    if request.method == "POST":
        form = ChatForm(request.POST)
        if form.is_valid():
            reply = "Chatbot backend not connected yet."
    else:
        form = ChatForm()

    return render(request, "resume_app/chatbot.html", {"form": form, "reply": reply})
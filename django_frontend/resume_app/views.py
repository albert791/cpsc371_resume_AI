import os
import sys
import uuid

from django.conf import settings
from django.contrib import messages
from django.shortcuts import redirect, render

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(CURRENT_DIR, "../.."))

if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from .forms import ChatForm, ResumeGenerationForm


def home(request):
    return render(request, "resume_app/home.html")


def generate_resume_view(request):
    if request.method == "POST":
        form = ResumeGenerationForm(request.POST, request.FILES)
        if form.is_valid():
            uploaded_file = form.cleaned_data["uploaded_resume"]
            job_description = form.cleaned_data["job_description"]

            # Create uploads directory if it does not exist
            upload_dir = os.path.join(settings.BASE_DIR, "uploads")
            os.makedirs(upload_dir, exist_ok=True)

            # Save file with unique name so it does not overwrite previous uploads
            unique_filename = f"{uuid.uuid4()}_{uploaded_file.name}"
            saved_file_path = os.path.join(upload_dir, unique_filename)

            with open(saved_file_path, "wb+") as destination:
                for chunk in uploaded_file.chunks():
                    destination.write(chunk)

            print("File saved at:", saved_file_path)

            # Demo preview text for now
            generated_resume = f"""TAILORED RESUME PREVIEW

Uploaded file name:
{uploaded_file.name}

Saved file path:
{saved_file_path}

Job description:
{job_description[:1000]}
"""

            request.session["generated_resume"] = generated_resume
            request.session["uploaded_resume_name"] = uploaded_file.name
            request.session["uploaded_resume_saved_name"] = unique_filename
            request.session["uploaded_resume_path"] = saved_file_path

            messages.success(request, "Resume uploaded and saved successfully.")
            return redirect("preview_resume")

        messages.error(request, "Please fix the errors below.")
    else:
        form = ResumeGenerationForm()

    return render(request, "resume_app/generate_resume.html", {"form": form})


def preview_resume(request):
    generated_resume = request.session.get("generated_resume", "")
    return render(
        request,
        "resume_app/preview_resume.html",
        {
            "generated_resume": generated_resume,
            "uploaded_resume_name": request.session.get("uploaded_resume_name", ""),
            "uploaded_resume_saved_name": request.session.get("uploaded_resume_saved_name", ""),
            "uploaded_resume_path": request.session.get("uploaded_resume_path", ""),
        },
    )


def chatbot(request):
    reply = None
    if request.method == "POST":
        form = ChatForm(request.POST)
        if form.is_valid():
            prompt = form.cleaned_data["message"].strip()
            if prompt:
                reply = (
                    "This is a frontend demo reply. "
                    "Your backend teammate can connect this page to the real chatbot later."
                )
    else:
        form = ChatForm()

    return render(request, "resume_app/chatbot.html", {"form": form, "reply": reply})
from django.contrib import messages
from django.shortcuts import redirect, render

from .forms import ChatForm, ResumeGenerationForm


def home(request):
    return render(request, "resume_app/home.html")


def generate_resume_view(request):
    if request.method == "POST":
        form = ResumeGenerationForm(request.POST, request.FILES)
        if form.is_valid():
            uploaded_file = form.cleaned_data["uploaded_resume"]
            job_description = form.cleaned_data["job_description"]

            try:
                resume_text = uploaded_file.read().decode(errors="ignore")
            except Exception:
                resume_text = "[Uploaded file preview unavailable for this file type.]"

            generated_resume = f"""TAILORED RESUME PREVIEW

Uploaded resume excerpt:
{resume_text[:1000]}

Job description:
{job_description[:1000]}
"""

            request.session["generated_resume"] = generated_resume
            request.session["uploaded_resume_name"] = getattr(uploaded_file, "name", "resume")
            messages.success(request, "Resume draft generated successfully.")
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

# Resume AI Assistant

CPSC 371 project for an AI-powered job application helper. Upload a base resume, paste a job description, generate a tailored draft, preview it, and ask the chatbot for job-search help.

The website is a Django app. Resume writing and chat run through a local LangGraph service backed by Ollama.

## Website screenshots

These screenshots were taken from the local site at `http://127.0.0.1:8000/`.

### Home

![Home page](screenshots/home.png)

### Generate a tailored resume

![Generate resume page](screenshots/generate.png)

### Preview

![Resume preview page](screenshots/preview.png)

After a successful generation, this page shows the tailored resume and a **Download PDF** button.

### Chatbot

![Chatbot page](screenshots/chatbot.png)

## Features

- Upload a resume as PDF, DOC, DOCX, or TXT
- Paste a target job description
- Generate a tailored resume draft
- Preview the result in the browser
- Download the generated resume as a PDF
- Ask the chatbot for resume or job-application advice

## Project layout

```text
cpsc371_resume_AI/
├── django_frontend/     # Website: pages, upload form, preview, chatbot
├── AI/                  # LangGraph service used by generation and chat
├── resume/              # Resume parsing and generation helpers
├── scrapper/            # Job scraping helper
├── ui/                  # Older Gradio chatbot UI
├── screenshots/         # Website screenshots used in this README
├── requierments.txt     # Python packages for the AI side
├── README.txt           # Original setup notes
└── README.md            # GitHub README
```

## Setup

1. Create and activate a virtual environment, then install the AI packages:

```bash
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requierments.txt
pip install -r django_frontend/requirements.txt
playwright install
```

2. Install [Ollama](https://ollama.com/download) and keep it running.

```bash
ollama pull phi3
ollama pull gemma4
```

The current LangGraph code uses `phi3`. The original setup notes also mention `gemma4`.

3. If this is the first Django run:

```bash
cd django_frontend
python manage.py migrate
cd ..
```

## How to run

Use two terminals after Ollama is running.

Terminal 1, start LangGraph:

```bash
cd AI
langgraph dev --allow-blocking
```

Terminal 2, start the website:

```bash
cd django_frontend
python manage.py runserver
```

Open [http://127.0.0.1:8000/](http://127.0.0.1:8000/).

## How to use the site

1. Open **Generate Resume**.
2. Upload a base resume.
3. Paste the job description.
4. Click **Generate Resume**.
5. Review the draft on **Preview**, then download the PDF if you want a file.
6. Use **Chatbot** for resume tips or job-application questions.

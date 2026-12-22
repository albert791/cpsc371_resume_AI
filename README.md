# AI Job Application Assistant

CPSC 371 project for job-search help. The website lets you upload a base resume, paste a job description, generate a tailored draft, preview it, and ask a chatbot for advice. A separate Python + Playwright scraper can collect Indeed job listings so you do not have to copy each posting by hand.

The website is a Django app. Resume writing and chat run through a local LangGraph service backed by Ollama. The scraper lives in `scrapper/` and is not a page on the website.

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
- Scrape Indeed Canada job cards with Playwright and save them to JSON

## Job scraper

`scrapper/scraper.py` is the web automation piece. It uses Python, Playwright, and BeautifulSoup to:

1. Open Indeed Canada for a search such as `software developer`
2. Wait for job cards
3. Read the title, company, and link from each card
4. Click a card and copy the job description
5. Save the cleaned results to `jobs_clean.json`

This replaces the repetitive step of opening search results and copying postings one by one. It does not watch job alerts, apply to jobs, or run a full hands-off job-search loop.

Run it from the project root after `playwright install`:

```bash
python scrapper/scraper.py
```

The default query in that file is `software developer`. Playwright is also used by the website to turn a generated resume into a PDF.

## Project layout

```text
cpsc371_resume_AI/
├── django_frontend/     # Website: pages, upload form, preview, chatbot
├── AI/                  # LangGraph service used by generation and chat
├── resume/              # Resume parsing and generation helpers
├── scrapper/            # Playwright scraper for Indeed job listings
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

To collect job postings instead of pasting one description, run the scraper separately:

```bash
python scrapper/scraper.py
```

## What this project currently does

This repo is a job-application helper with three working parts:

- a Django website for resume upload, tailored resume generation, preview, PDF download, and chat
- a LangGraph + Ollama backend for resume writing and chat
- a Playwright scraper that searches Indeed and saves job listings

It does not currently run as a fully autonomous agent that plans a job search, checks alerts, adapts the workflow, and submits applications. Application submission is only a stub in `agent/nodes.py`, and the website still asks the user to paste a job description.

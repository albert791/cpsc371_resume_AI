from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
import urllib.parse
import json

def scrape_jobs(query: str, site: str = "https://ca.indeed.com") -> list:
    encoded_query = urllib.parse.quote(query)
    html = None

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)  # set False for debugging
        page = browser.new_page(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36"
        )

        page.goto(f"{site}/jobs?q={encoded_query}&l=Canada")
        # page.wait_for_load_state("networkidle")

        html = page.content()

        with open("debug.html", "w", encoding="utf-8") as f:
            f.write(html)

        browser.close()

    soup = BeautifulSoup(html, "html.parser")
    jobs = []

    for card in soup.select("div.job_seen_beacon"):
        title_el = card.select_one(".jobTitle")
        company_el = card.select_one(".companyName")
        description_el = card.select_one(".job-snippet")
        anchor_el = card.select_one("a")

        jobs.append({
            "title": title_el.get_text(strip=True) if title_el else None,
            "company": company_el.get_text(strip=True) if company_el else None,
            "description": description_el.get_text(strip=True) if description_el else None,
            "url": "https://ca.indeed.com" + anchor_el["href"] if anchor_el else None,
        })

    return jobs


def clean_jobs(jobs):
    cleaned = []

    for job in jobs:
        title = job.get("title") or "N/A"
        company = job.get("company") or "N/A"
        description = job.get("description") or ""
        url = job.get("url") or ""

        # Only skip completely broken entries
        if title == "N/A" and company == "N/A":
            continue

        cleaned_job = {
            "title": title.strip(),
            "company": company.strip(),
            "location": "Canada",
            "description": description.strip()[:300],
            "url": url.strip(),
            "source": "Indeed"
        }

        cleaned.append(cleaned_job)

    return cleaned


def save_to_json(jobs, filename="jobs_clean.json"):
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(jobs, f, indent=2, ensure_ascii=False)

    print(f"Saved {len(jobs)} jobs to {filename}")



if __name__ == "__main__":
    raw_jobs = scrape_jobs("software developer")
    print(f"Raw jobs found: {len(raw_jobs)}")
    cleaned_jobs = clean_jobs(raw_jobs)
    print(f"Cleaned jobs: {len(cleaned_jobs)}")
    save_to_json(cleaned_jobs)
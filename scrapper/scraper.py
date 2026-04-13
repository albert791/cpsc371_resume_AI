from playwright.sync_api import sync_playwright
from playwright_stealth.stealth import Stealth
from bs4 import BeautifulSoup
import urllib.parse
import json
import time
import random


def scrape_jobs(query: str, site: str = "https://ca.indeed.com") -> list:
    encoded_query = urllib.parse.quote(query)

    jobs = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        )
        page = context.new_page()

        # Apply stealth
        stealth = Stealth()
        stealth.apply_stealth_sync(page)

        print("Opening Indeed...")
        page.goto(f"{site}/jobs?q={encoded_query}&l=Canada")

        time.sleep(random.uniform(4, 7))

        # Wait for job cards
        page.wait_for_selector(".job_seen_beacon", timeout=20000)

        job_cards = page.query_selector_all(".job_seen_beacon")

        print(f"Found {len(job_cards)} job cards")

        for i, card in enumerate(job_cards[:10]):  # limit to 10 for safety
            try:
                title = card.query_selector("h2.jobTitle").inner_text()
            except:
                title = "N/A"

            try:
                company = card.query_selector("[data-testid='company-name']").inner_text()
            except:
                company = "N/A"

            try:
                link_el = card.query_selector("h2.jobTitle a")
                url = "https://ca.indeed.com" + link_el.get_attribute("href")
            except:
                url = None

            # 👇 CLICK JOB TO LOAD DESCRIPTION
            try:
                card.click()
                time.sleep(random.uniform(2, 4))

                # Wait for right panel description
                page.wait_for_selector("#jobDescriptionText", timeout=10000)

                desc_html = page.inner_html("#jobDescriptionText")
                soup = BeautifulSoup(desc_html, "html.parser")
                description = soup.get_text(separator=" ", strip=True)

            except Exception as e:
                print(f"Failed to get description for job {i}")
                description = ""

            jobs.append({
                "title": title.strip(),
                "company": company.strip(),
                "description": description[:500],
                "url": url
            })

        browser.close()

    return jobs


def clean_jobs(jobs):
    cleaned = []
    for job in jobs:
        if job["title"] == "N/A" and job["company"] == "N/A":
            continue

        cleaned.append({
            "title": job["title"],
            "company": job["company"],
            "location": "Canada",
            "description": job["description"],
            "url": job["url"],
            "source": "Indeed"
        })

    return cleaned


def save_to_json(jobs, filename="jobs_clean.json"):
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(jobs, f, indent=2, ensure_ascii=False)

    print(f"Saved {len(jobs)} jobs to {filename}")


if __name__ == "__main__":
    query = "software developer"

    raw_jobs = scrape_jobs(query)
    print(f"Raw jobs found: {len(raw_jobs)}")

    if raw_jobs:
        cleaned_jobs = clean_jobs(raw_jobs)
        save_to_json(cleaned_jobs)
    else:
        print("No jobs found")
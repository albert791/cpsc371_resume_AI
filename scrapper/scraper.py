# scraper/scraper.py
from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup

def scrape_jobs(query: str, site: str = "https://ca.indeed.com") -> list:
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(f"{site}/jobs?q={query}&l=Canada")
        page.wait_for_load_state("networkidle")
        html = page.content()
        browser.close()

    soup = BeautifulSoup(html, "html.parser")
    jobs = []

    for card in soup.select(".job_seen_beacon"):
        title_el       = card.select_one(".jobTitle")
        company_el     = card.select_one(".companyName")
        description_el = card.select_one(".job-snippet")
        anchor_el      = card.select_one("a")

        jobs.append({
            "title":       title_el.get_text(strip=True)       if title_el       else None,
            "company":     company_el.get_text(strip=True)     if company_el     else None,
            "description": description_el.get_text(strip=True) if description_el else None,
            "url":         "https://ca.indeed.com" + anchor_el["href"] if anchor_el else None,
        })

    return jobs
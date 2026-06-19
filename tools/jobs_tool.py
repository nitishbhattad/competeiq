import requests
from bs4 import BeautifulSoup
import feedparser
from urllib.parse import quote


def fetch_company_jobs(company_name: str) -> list[dict]:
    jobs = []

    # Source 1 — Google News hiring signals (fixed URL encoding)
    try:
        query = quote(f"{company_name} hiring jobs 2026")
        url = f"https://news.google.com/rss/search?q={query}&hl=en-US&gl=US&ceid=US:en"
        feed = feedparser.parse(url)
        print(f"Google News entries found: {len(feed.entries)}")

        for entry in feed.entries[:10]:
            clean_summary = BeautifulSoup(
                entry.get("summary", ""), "html.parser"
            ).get_text()
            jobs.append({
                "title": entry.get("title", "Unknown"),
                "company": company_name,
                "location": "See article",
                "summary": clean_summary[:300],
                "link": entry.get("link", ""),
                "source": "News"
            })
    except Exception as e:
        print(f"Google News error: {e}")

    # Source 2 — Remotive (loosened matching)
    try:
        url = f"https://remotive.com/api/remote-jobs?search={company_name}&limit=20"
        response = requests.get(url, timeout=10)
        data = response.json()
        print(f"Remotive total jobs: {len(data.get('jobs', []))}")

        for job in data.get("jobs", []):
            company_match = company_name.lower() in job.get("company_name", "").lower()
            title_match = company_name.lower() in job.get("title", "").lower()
            desc_match = company_name.lower() in job.get("description", "").lower()

            if company_match or title_match or desc_match:
                clean_desc = BeautifulSoup(
                    job.get("description", "")[:300], "html.parser"
                ).get_text()
                jobs.append({
                    "title": job.get("title", "Unknown"),
                    "company": job.get("company_name", company_name),
                    "location": job.get("candidate_required_location", "Remote"),
                    "summary": clean_desc,
                    "link": job.get("url", ""),
                    "source": "Remotive"
                })
    except Exception as e:
        print(f"Remotive error: {e}")

    return jobs


def format_jobs_for_agent(jobs: list[dict], company_name: str) -> str:
    if not jobs:
        return f"No hiring signals found for {company_name}."

    formatted = [f"Total hiring signals found: {len(jobs)}\n"]

    for i, job in enumerate(jobs, 1):
        entry = (
            f"Signal {i}:\n"
            f"Title: {job['title']}\n"
            f"Company: {job['company']}\n"
            f"Location: {job['location']}\n"
            f"Summary: {job['summary']}\n"
            f"Source: {job['source']}\n"
            f"Link: {job['link']}"
        )
        formatted.append(entry)

    return "\n---\n".join(formatted)


if __name__ == "__main__":
    company = "Notion"
    print(f"Fetching hiring signals for: {company}\n")
    jobs = fetch_company_jobs(company)
    print(f"\nTotal jobs collected: {len(jobs)}")
    formatted = format_jobs_for_agent(jobs, company)
    print(formatted)

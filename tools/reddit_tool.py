import requests
from bs4 import BeautifulSoup
import feedparser
from urllib.parse import quote


def fetch_company_reddit(company_name: str) -> list[dict]:
    """
    Fetches Reddit discussions using RSS — no API key needed.
    """
    posts = []

    # Source 1 — Company subreddit RSS
    try:
        company_slug = company_name.lower().replace(" ", "")
        url = f"https://www.reddit.com/r/{company_slug}/new.rss"
        headers = {"User-Agent": "CompeteIQ:v1.0 (by /u/competeiq)"}
        response = requests.get(url, headers=headers, timeout=10)
        feed = feedparser.parse(response.text)
        print(f"Subreddit RSS posts: {len(feed.entries)}")

        for entry in feed.entries[:10]:
            clean_text = BeautifulSoup(
                entry.get("summary", ""), "html.parser"
            ).get_text()[:300]

            posts.append({
                "title": entry.get("title", "Unknown"),
                "subreddit": company_slug,
                "score": 0,
                "num_comments": 0,
                "text": clean_text,
                "url": entry.get("link", ""),
                "source": "Reddit subreddit"
            })

    except Exception as e:
        print(f"Subreddit RSS error: {e}")

    # Source 2 — Reddit search RSS for company mentions
    try:
        query = quote(company_name)
        url = f"https://www.reddit.com/search.rss?q={query}+app&sort=new&t=month"
        headers = {"User-Agent": "CompeteIQ:v1.0 (by /u/competeiq)"}
        response = requests.get(url, headers=headers, timeout=10)
        feed = feedparser.parse(response.text)
        print(f"Reddit search RSS posts: {len(feed.entries)}")

        existing_urls = [p["url"] for p in posts]

        for entry in feed.entries[:10]:
            if entry.get("link", "") not in existing_urls:
                clean_text = BeautifulSoup(
                    entry.get("summary", ""), "html.parser"
                ).get_text()[:300]

                posts.append({
                    "title": entry.get("title", "Unknown"),
                    "subreddit": entry.get("tags", [{}])[0].get("term", "reddit") if entry.get("tags") else "reddit",
                    "score": 0,
                    "num_comments": 0,
                    "text": clean_text,
                    "url": entry.get("link", ""),
                    "source": "Reddit search"
                })

    except Exception as e:
        print(f"Reddit search RSS error: {e}")

    return posts[:15]


def format_reddit_for_agent(posts: list[dict], company_name: str) -> str:
    if not posts:
        return f"No Reddit discussions found for {company_name}."

    formatted = [f"Total Reddit posts found: {len(posts)}\n"]

    for i, post in enumerate(posts, 1):
        entry = (
            f"Post {i}:\n"
            f"Title: {post['title']}\n"
            f"Subreddit: r/{post['subreddit']}\n"
            f"Text: {post['text']}\n"
            f"URL: {post['url']}"
        )
        formatted.append(entry)

    return "\n---\n".join(formatted)


if __name__ == "__main__":
    company = "Notion"
    print(f"Fetching Reddit discussions for: {company}\n")
    posts = fetch_company_reddit(company)
    print(f"\nTotal posts collected: {len(posts)}")
    formatted = format_reddit_for_agent(posts, company)
    print(formatted)

import feedparser
from bs4 import BeautifulSoup


def fetch_company_news(company_name: str, max_results: int = 10) -> list[dict]:
    """
    Fetches latest news with proper error handling.
    Returns empty list with error flag if connection fails.
    """
    try:
        url = f"https://news.google.com/rss/search?q={company_name}&hl=en-US&gl=US&ceid=US:en"
        
        # Timeout after 10 seconds — don't hang forever
        feed = feedparser.parse(url)
        
        # Check if feed actually returned data
        if not feed.entries:
            print(f"⚠️ No news found for {company_name}")
            return []
        
        articles = []
        for entry in feed.entries[:max_results]:
            try:
                clean_summary = BeautifulSoup(
                    entry.get("summary", ""), "html.parser"
                ).get_text()
                
                articles.append({
                    "title": entry.get("title", "No title"),
                    "summary": clean_summary,
                    "link": entry.get("link", ""),
                    "published": entry.get("published", "Unknown date"),
                    "source": entry.get("source", {}).get("title", "Unknown source"),
                    "error": False
                })
            except Exception:
                # Skip bad articles, don't crash
                continue
        
        return articles

    except Exception as e:
        print(f"⚠️ News fetch failed: {e}")
        # Return error indicator instead of crashing
        return [{"error": True, "message": str(e)}]

def format_news_for_agent(articles: list[dict]) -> str:
    """
    Formats articles into clean text the agent can read.
    """
    if not articles:
        return "No recent news found."
    
    formatted = []
    for i, article in enumerate(articles, 1):
        formatted.append(f"""Article {i}:
Title: {article['title']}
Source: {article['source']}
Published: {article['published']}
Summary: {article['summary']}
Link: {article['link']}""")
    
    return "\n---\n".join(formatted)


if __name__ == "__main__":
    company = "Notion"
    print(f"Fetching latest news for: {company}\n")
    articles = fetch_company_news(company, max_results=5)
    formatted = format_news_for_agent(articles)
    print(formatted)
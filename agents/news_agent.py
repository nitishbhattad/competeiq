import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate
from tools.news_tool import fetch_company_news, format_news_for_agent

load_dotenv()


def run_news_agent(company_name: str) -> dict:
    fallback = {
        "company": company_name,
        "raw_articles": [],
        "analysis": "News analysis unavailable - connection failed.",
        "status": "failed"
    }

    try:
        llm = ChatGroq(
            model="llama-3.1-8b-instant",
            groq_api_key=os.getenv("GROQ_API_KEY"),
            timeout=30,
            max_retries=2
        )

        print(f"Fetching news for {company_name}...")
        articles = fetch_company_news(company_name, max_results=10)

        if not articles:
            print("No articles found - skipping news analysis")
            return {**fallback, "status": "no_data"}

        if articles[0].get("error"):
            print("News fetch error - skipping news analysis")
            return fallback

        formatted_news = format_news_for_agent(articles)

        prompt = PromptTemplate(
            input_variables=["company_name", "news"],
            template="""You are a competitive intelligence analyst.
Analyze news about {company_name} the company.

News articles:
{news}

Write a competitive intelligence brief:
- RELEVANT ARTICLES FOUND: (count)
- KEY DEVELOPMENTS:
- STRATEGIC MOVES:
- RISKS/CHALLENGES:
- OVERALL SENTIMENT:
- CONFIDENCE LEVEL: (High/Medium/Low based on number of relevant articles)
- TOP INSIGHT:

If fewer than 3 relevant articles found mark CONFIDENCE LEVEL as Low."""
        )

        chain = prompt | llm

        print("Agent analyzing news...")
        response = chain.invoke({
            "company_name": company_name,
            "news": formatted_news
        })

        return {
            "company": company_name,
            "raw_articles": articles,
            "analysis": response.content,
            "status": "success"
        }

    except Exception as e:
        print(f"News agent failed: {e}")
        return fallback


if __name__ == "__main__":
    result = run_news_agent("Notion")
    print("\n" + "="*50)
    print("COMPETITIVE INTELLIGENCE REPORT")
    print("="*50)
    print(f"Company: {result['company']}")
    print(f"Status: {result['status']}")
    print("\nANALYSIS:")
    print(result['analysis'])
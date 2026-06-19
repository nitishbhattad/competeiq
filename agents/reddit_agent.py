import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate
from tools.reddit_tool import fetch_company_reddit, format_reddit_for_agent

load_dotenv()


def run_reddit_agent(company_name):
    fallback = {
        "company": company_name,
        "raw_posts": [],
        "analysis": "Reddit sentiment unavailable - connection failed.",
        "status": "failed"
    }

    try:
        llm = ChatGroq(
            model="llama-3.1-8b-instant",
            groq_api_key=os.getenv("GROQ_API_KEY"),
            timeout=30,
            max_retries=2
        )

        print("Fetching Reddit sentiment for " + company_name + "...")
        posts = fetch_company_reddit(company_name)

        if not posts:
            print("No Reddit posts found")
            return {**fallback, "status": "no_data"}

        formatted_posts = format_reddit_for_agent(posts, company_name)

        prompt = PromptTemplate(
            input_variables=["company_name", "posts"],
            template="You are a sentiment analyst. Analyze Reddit posts about {company_name}: {posts}. Give OVERALL SENTIMENT, TOP COMPLAINTS, WHAT USERS LOVE, COMPETITORS MENTIONED, FEATURE REQUESTS, CONFIDENCE LEVEL, KEY INSIGHT."
        )

        chain = prompt | llm

        print("Agent analyzing Reddit sentiment...")
        response = chain.invoke({
            "company_name": company_name,
            "posts": formatted_posts
        })

        return {
            "company": company_name,
            "raw_posts": posts,
            "analysis": response.content,
            "status": "success"
        }

    except Exception as e:
        print("Reddit agent failed: " + str(e))
        return fallback


if __name__ == "__main__":
    result = run_reddit_agent("Notion")
    print("REDDIT SENTIMENT REPORT")
    print("Company: " + result["company"])
    print("Status: " + result["status"])
    print("ANALYSIS:")
    print(result["analysis"])

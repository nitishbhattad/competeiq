import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate
from tools.jobs_tool import fetch_company_jobs, format_jobs_for_agent

load_dotenv()


def run_jobs_agent(company_name: str) -> dict:
    """
    Jobs Monitor Agent with full error handling.
    """

    fallback = {
        "company": company_name,
        "raw_jobs": [],
        "analysis": "Hiring analysis unavailable — connection failed.",
        "status": "failed"
    }

    try:
        llm = ChatGroq(
            model="llama-3.1-8b-instant",
            groq_api_key=os.getenv("GROQ_API_KEY"),
            timeout=30,
            max_retries=2
        )

        print(f"Fetching hiring signals for {company_name}...")
        jobs = fetch_company_jobs(company_name)

        if not jobs:
            print("⚠️ No hiring signals found — skipping jobs analysis")
            return {**fallback, "status": "no_data"}

        formatted_jobs = format_jobs_for_agent(jobs, company_name)

        prompt = PromptTemplate(
            input_variables=["company_name", "jobs"],
            template="""
You are a competitive intelligence analyst specializing in hiring patterns.
Analyze these hiring signals for {company_name} the company.

Hiring signals:
{jobs}

Your tasks:
1. Filter out signals NOT actually about {company_name} the company
2. From relevant signals identify:
   - What roles are they hiring for
   - Which departments are growing
   - What does the hiring pattern reveal about their strategy
3. Write a hiring intelligence brief:
   - RELEVANT SIGNALS FOUND: (count)
   - KEY ROLES HIRING FOR:
   - DEPARTMENTS GROWING:
   - STRATEGIC INTERPRETATION:
   - CONFIDENCE LEVEL: (High/Medium/Low based on data quality)
   - HIRING SIGNAL STRENGTH: (Strong/Moderate/Weak)

Be concise and factual.
"""
        )

        chain = prompt | llm

        print("Agent analyzing hiring signals...")
        response = chain.invoke({
            "company_name": company_name,
            "jobs": formatted_jobs
        })

        return {
            "company": company_name,
            "raw_jobs": jobs,
            "analysis": response.content,
            "status": "success"
        }

    except Exception as e:
        print(f"⚠️ Jobs agent failed: {e}")
        return fallback


if __name__ == "__main__":
    result = run_jobs_agent("Notion")
    print("\n" + "="*50)
    print("HIRING INTELLIGENCE REPORT")
    print("="*50)
    print(f"Company: {result['company']}")
    print(f"Status: {result['status']}")
    print("\nANALYSIS:")
    print(result['analysis'])

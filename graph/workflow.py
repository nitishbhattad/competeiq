import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from typing import TypedDict
from langgraph.graph import StateGraph, END
from agents.news_agent import run_news_agent
from agents.jobs_agent import run_jobs_agent
from agents.reddit_agent import run_reddit_agent
from rag.memory import save_report, get_changes_summary
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate

load_dotenv()


class CompanyState(TypedDict):
    company_name: str
    news_analysis: str
    jobs_analysis: str
    reddit_analysis: str
    past_context: str
    final_report: str
    failed_sources: list


def news_node(state: CompanyState) -> CompanyState:
    print("\n[Node 1] News Agent running...")
    try:
        result = run_news_agent(state["company_name"])
        if result["status"] == "failed":
            print("⚠️ News agent failed — continuing without news")
            state["news_analysis"] = "News unavailable at this time."
            state["failed_sources"].append("news")
        else:
            state["news_analysis"] = result["analysis"]
            print("✅ News agent complete")
    except Exception as e:
        print(f"⚠️ News node crashed: {e}")
        state["news_analysis"] = "News unavailable at this time."
        state["failed_sources"].append("news")
    return state


def jobs_node(state: CompanyState) -> CompanyState:
    print("\n[Node 2] Jobs Agent running...")
    try:
        result = run_jobs_agent(state["company_name"])
        if result["status"] == "failed":
            print("⚠️ Jobs agent failed — continuing without jobs")
            state["jobs_analysis"] = "Hiring signals unavailable at this time."
            state["failed_sources"].append("jobs")
        else:
            state["jobs_analysis"] = result["analysis"]
            print("✅ Jobs agent complete")
    except Exception as e:
        print(f"⚠️ Jobs node crashed: {e}")
        state["jobs_analysis"] = "Hiring signals unavailable at this time."
        state["failed_sources"].append("jobs")
    return state


def reddit_node(state: CompanyState) -> CompanyState:
    print("\n[Node 3] Reddit Agent running...")
    try:
        result = run_reddit_agent(state["company_name"])
        if result["status"] == "failed":
            print("⚠️ Reddit agent failed — continuing without Reddit")
            state["reddit_analysis"] = "Reddit sentiment unavailable at this time."
            state["failed_sources"].append("reddit")
        else:
            state["reddit_analysis"] = result["analysis"]
            print("✅ Reddit agent complete")
    except Exception as e:
        print(f"⚠️ Reddit node crashed: {e}")
        state["reddit_analysis"] = "Reddit sentiment unavailable at this time."
        state["failed_sources"].append("reddit")
    return state


def memory_node(state: CompanyState) -> CompanyState:
    print("\n[Node 4] Memory Agent running...")
    try:
        past_context = get_changes_summary(
            state["company_name"],
            state["news_analysis"]
        )
        state["past_context"] = past_context
        print("✅ Memory agent complete")
    except Exception as e:
        print(f"⚠️ Memory node failed: {e}")
        state["past_context"] = "No previous reports available."
    return state


def synthesizer_node(state: CompanyState) -> CompanyState:
    print("\n[Node 5] Synthesizer Agent running...")

    try:
        llm = ChatGroq(
            model="llama-3.1-8b-instant",
            groq_api_key=os.getenv("GROQ_API_KEY"),
            timeout=30,
            max_retries=2
        )

        if state["failed_sources"]:
            failed = ", ".join(state["failed_sources"])
            print(f"⚠️ Note: these sources failed: {failed}")

        prompt = PromptTemplate(
            input_variables=["company", "news", "jobs", "reddit", "past", "failed"],
            template="""
You are a senior competitive intelligence analyst.
Combine these intelligence reports about {company} into one executive brief.

NEWS INTELLIGENCE:
{news}

HIRING INTELLIGENCE:
{jobs}

REDDIT SENTIMENT:
{reddit}

HISTORICAL CONTEXT (from memory):
{past}

Note: The following sources were unavailable: {failed}

Write a final executive intelligence report:

COMPANY: {company}

EXECUTIVE SUMMARY: (3-4 sentences covering the most important findings)

KEY FINDINGS:
1. (from news)
2. (from hiring signals)
3. (from user sentiment)

WHAT CHANGED SINCE LAST REPORT: (compare with historical context if available)

STRATEGIC OPPORTUNITIES:

RISK FLAGS:

DATA QUALITY NOTE: (mention if any sources were unavailable)

OVERALL THREAT LEVEL: (Low / Medium / High + one line reason)
"""
        )

        chain = prompt | llm

        response = chain.invoke({
            "company": state["company_name"],
            "news": state["news_analysis"],
            "jobs": state["jobs_analysis"],
            "reddit": state["reddit_analysis"],
            "past": state["past_context"],
            "failed": ", ".join(state["failed_sources"]) if state["failed_sources"] else "None"
        })

        state["final_report"] = response.content
        print("✅ Synthesizer complete")

        # Save report to memory
        save_report(state["company_name"], state["final_report"])

    except Exception as e:
        print(f"⚠️ Synthesizer failed: {e}")
        state["final_report"] = f"Analysis failed: {e}"

    return state


def build_graph():
    graph = StateGraph(CompanyState)

    graph.add_node("news_agent", news_node)
    graph.add_node("jobs_agent", jobs_node)
    graph.add_node("reddit_agent", reddit_node)
    graph.add_node("memory_agent", memory_node)
    graph.add_node("synthesizer", synthesizer_node)

    graph.set_entry_point("news_agent")
    graph.add_edge("news_agent", "jobs_agent")
    graph.add_edge("jobs_agent", "reddit_agent")
    graph.add_edge("reddit_agent", "memory_agent")
    graph.add_edge("memory_agent", "synthesizer")
    graph.add_edge("synthesizer", END)

    return graph.compile()


def analyze_company(company_name: str) -> str:
    print(f"\nStarting CompeteIQ analysis for: {company_name}")
    print("="*50)

    app = build_graph()

    initial_state = {
        "company_name": company_name,
        "news_analysis": "",
        "jobs_analysis": "",
        "reddit_analysis": "",
        "past_context": "",
        "final_report": "",
        "failed_sources": []
    }

    final_state = app.invoke(initial_state)
    return final_state["final_report"]


if __name__ == "__main__":
    report = analyze_company("Notion")
    print("\n" + "="*50)
    print("FINAL COMPETITIVE INTELLIGENCE REPORT")
    print("="*50)
    print(report)

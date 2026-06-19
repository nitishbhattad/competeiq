import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import chromadb
from datetime import datetime


# Initialize ChromaDB locally
chroma_client = chromadb.PersistentClient(path="./memory_store")
collection = chroma_client.get_or_create_collection(name="company_reports")


def save_report(company_name: str, report: str):
    """
    Saves a company intelligence report to ChromaDB memory.
    """
    try:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
        doc_id = f"{company_name.lower()}_{datetime.now().strftime('%Y%m%d%H%M%S')}"

        collection.add(
            documents=[report],
            metadatas=[{
                "company": company_name.lower(),
                "timestamp": timestamp,
                "date": datetime.now().strftime("%Y-%m-%d")
            }],
            ids=[doc_id]
        )
        print(f"✅ Report saved to memory for {company_name}")
    except Exception as e:
        print(f"⚠️ Could not save to memory: {e}")


def get_past_reports(company_name: str, n_results: int = 3) -> list[dict]:
    """
    Retrieves past reports for a company from ChromaDB memory.
    """
    try:
        results = collection.query(
            query_texts=[f"intelligence report {company_name}"],
            n_results=n_results,
            where={"company": company_name.lower()}
        )

        reports = []
        for i, doc in enumerate(results["documents"][0]):
            reports.append({
                "report": doc,
                "metadata": results["metadatas"][0][i]
            })

        return reports

    except Exception as e:
        print(f"⚠️ Could not retrieve memory: {e}")
        return []


def get_changes_summary(company_name: str, current_report: str) -> str:
    """
    Compares current report with past reports to identify changes.
    """
    past_reports = get_past_reports(company_name, n_results=1)

    if not past_reports:
        return "No previous reports found. This is the first analysis."

    last_report = past_reports[0]
    last_date = last_report["metadata"]["timestamp"]

    return f"""
PREVIOUS REPORT DATE: {last_date}
PREVIOUS REPORT SUMMARY:
{last_report['report'][:500]}...

NOTE: Compare with current report to identify what has changed.
"""


if __name__ == "__main__":
    # Test memory
    save_report("TestCompany", "This is a test report about TestCompany.")
    past = get_past_reports("TestCompany")
    print(f"Retrieved {len(past)} past reports")
    print(past[0]["report"] if past else "No reports found")

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
from graph.workflow import analyze_company

st.set_page_config(
    page_title="CompeteIQ",
    page_icon="🔍",
    layout="wide"
)

st.title("🔍 CompeteIQ")
st.subheader("Autonomous Competitor Intelligence Agent")
st.markdown("Powered by LangChain + LangGraph + Multi-Agent AI")

st.divider()

company = st.text_input(
    "Enter company name to analyze:",
    placeholder="e.g. Notion, OpenAI, Stripe..."
)

if st.button("Analyze", type="primary"):
    if not company:
        st.warning("Please enter a company name.")
    else:
        with st.spinner(f"Running 4 AI agents on {company}..."):

            progress = st.empty()

            progress.info("Agent 1/4 — Fetching live news...")
            import time
            time.sleep(1)

            progress.info("Agent 2/4 — Analyzing hiring signals...")
            time.sleep(1)

            progress.info("Agent 3/4 — Reading Reddit sentiment...")
            time.sleep(1)

            progress.info("Agent 4/4 — Synthesizing final report...")

            report = analyze_company(company)
            progress.empty()

        st.success(f"Analysis complete for {company}")
        st.divider()

        col1, col2 = st.columns([2, 1])

        with col1:
            st.markdown("## Intelligence Report")
            st.markdown(report)

        with col2:
            st.markdown("## Sources Used")
            st.markdown("""
            - 📰 Google News RSS
            - 💼 Job postings
            - 💬 Reddit discussions
            """)
            st.markdown("## Agents Used")
            st.markdown("""
            - 🔵 News Monitor Agent
            - 🟢 Jobs Monitor Agent
            - 🟠 Reddit Sentiment Agent
            - 🔴 Synthesizer Agent
            """)

st.divider()
st.caption("Built with LangChain + LangGraph | CompeteIQ v1.0")
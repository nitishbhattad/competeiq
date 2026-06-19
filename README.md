# CompeteIQ

**Autonomous multi-agent competitive intelligence system.** Type a company name — four AI agents independently gather live signals across news, hiring activity, and public sentiment, then synthesize everything into a single executive intelligence report.

Built to learn and demonstrate production patterns for agentic AI systems: multi-agent orchestration, shared state, tool calling, memory, and graceful failure handling.

---

## What it does

Give CompeteIQ a company name. It will:

1. Pull live news coverage and filter out noise
2. Detect hiring signals that reveal strategic direction
3. Read real user sentiment from Reddit
4. Compare findings against the company's last analysis (memory)
5. Synthesize everything into one executive brief with a threat-level rating

No manual research. No tab-switching between five different sources. One input, one structured report.

---

## Architecture

```
                         ┌─────────────────┐
                         │   User Input     │
                         │  "Analyze Acme"  │
                         └────────┬─────────┘
                                  │
                                  ▼
                         ┌─────────────────┐
                         │   LangGraph      │
                         │  Orchestrator    │
                         └────────┬─────────┘
                                  │
            ┌─────────────┬──────┴──────┬─────────────┐
            ▼             ▼             ▼             
   ┌────────────────┐ ┌────────────────┐ ┌─────────────────┐
   │  News Agent     │ │  Jobs Agent     │ │  Reddit Agent    │
   │  Google News    │ │  Hiring signals │ │  User sentiment  │
   └────────┬────────┘ └────────┬────────┘ └────────┬─────────┘
            │                   │                    │
            └───────────────────┼────────────────────┘
                                 ▼
                       ┌──────────────────┐
                       │   Memory Agent    │
                       │  ChromaDB lookup  │
                       │  (past reports)   │
                       └────────┬──────────┘
                                 ▼
                       ┌──────────────────┐
                       │ Synthesizer Agent │
                       │  Final report +   │
                       │  change detection │
                       └────────┬──────────┘
                                 ▼
                       ┌──────────────────┐
                       │  Executive Brief  │
                       │   (Streamlit UI)  │
                       └──────────────────┘
```

Each agent is independent — it fetches its own data and reasons about it with an LLM call. All four share a single `CompanyState` object that flows through the LangGraph pipeline. If any one source fails (rate limits, network errors, empty results), the system degrades gracefully and still produces a report from whatever data is available.

---

## Tech stack

| Layer | Technology |
|---|---|
| Agent orchestration | LangGraph |
| LLM framework | LangChain |
| LLM | Groq (Llama 3.1 8B Instant) |
| Memory / vector store | ChromaDB |
| Data sources | Google News RSS, Remotive API, Reddit RSS |
| UI | Streamlit |
| Containerization | Docker |

---

## Why multi-agent instead of one LLM call

A single prompt asking "tell me about company X" only returns what the model already knows from training — stale by definition. CompeteIQ's agents each go out and fetch **live** data, then reason over it independently before a final agent reconciles all three perspectives. This mirrors how a real intelligence team works: specialists gather signals in their domain, an analyst synthesizes the findings.

---

## Running locally

```bash
git clone https://github.com/nitishbhattad/competeiq.git
cd competeiq
cp .env.example .env   # add your GROQ_API_KEY
docker build -t competeiq .
docker run -p 8501:8501 --env-file .env competeiq
```

Open `http://localhost:8501`.

### Without Docker

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
streamlit run ui/app.py
```

---

## Project structure

```
competeiq/
├── agents/              # One file per specialized agent
│   ├── news_agent.py
│   ├── jobs_agent.py
│   ├── reddit_agent.py
├── tools/               # Raw data-fetching functions (no LLM)
│   ├── news_tool.py
│   ├── jobs_tool.py
│   ├── reddit_tool.py
├── graph/
│   └── workflow.py       # LangGraph state, nodes, edges
├── rag/
│   └── memory.py          # ChromaDB persistence + change detection
├── ui/
│   └── app.py              # Streamlit interface
├── main.py                  # CLI entry point
├── Dockerfile
└── requirements.txt
```

---

## Design decisions

**Tool / Agent separation.** Each data source has a "tool" (pure data fetching, no LLM) and an "agent" (LLM reasoning over that data). This keeps fetching logic testable independently of prompting logic.

**Shared state over direct agent-to-agent calls.** Agents never call each other directly — they read and write to a single `TypedDict` state object. This makes the pipeline easy to extend (adding a fifth agent means adding one node and one edge, not rewiring existing agents).

**Fail-soft, not fail-hard.** Every agent wraps its work in a try/except with a fallback response. A Reddit rate-limit or a dead RSS feed degrades the report quality but never crashes the run.

**Local memory via ChromaDB.** Each report is embedded and stored so the next analysis of the same company can highlight what changed since last time — turning a one-off lookup into a tracked signal over time.

---

## Known limitations

- Public RSS/API sources only — no paid data feeds, so coverage on smaller or private companies is thin
- Single LLM call per agent — no self-critique or multi-pass verification yet
- No scheduled/automated runs yet — each analysis is triggered manually

## Roadmap

- [ ] Scheduled daily monitoring with email alerts on threat-level changes
- [ ] Confidence scoring per finding based on source count and agreement
- [ ] Cloud deployment with multi-company dashboard
- [ ] LangSmith tracing for full observability

---

## Author

Built by Nitish Bhattad — [LinkedIn](https://linkedin.com/in/nitish-bhattad-457820150) · [GitHub](https://github.com/nitishbhattad)

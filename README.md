# YouTube Research & Script Agent System

A multi-agent AI system that researches a topic and writes a production-ready
YouTube script, built with Groq, Tavily, BeautifulSoup, and LangChain.

## Architecture

```
Topic Input
    │
    ▼
┌─────────────┐     ReAct Agent + Tools
│ Supervisor  │────▶│ Researcher Agent │──▶ Tavily Search
│  (Router)   │     │                  │──▶ BeautifulSoup Scraper
└─────────────┘     └──────────────────┘──▶ YouTube Transcript Tool
    │                        │
    │                        ▼
    │                 Research Brief
    │                        │
    ▼                        ▼
┌─────────────┐     LCEL Chain
│ Supervisor  │────▶│ Script Writer   │
│  (Router)   │     │ Agent           │
└─────────────┘     └─────────────────┘
    │                        │
    ▼                        ▼
  Done                 Final Script
```

- **Supervisor**: Routes state through the pipeline (research → write → done) using an LLM-based router chain.
- **Researcher Agent**: LangChain ReAct agent with Tavily search, BeautifulSoup scraper, and YouTube transcript tools. Iteratively researches until it has a complete brief.
- **Script Writer Agent**: Pure LCEL `Runnable` chain (prompt | llm | parser) — no tools needed, so no agent overhead.
- **Pipeline**: The whole system exposed as one composable LCEL `Runnable`.

## Project Structure

```
youtube-research-agent/
│
├── agents/
│   ├── __init__.py
│   ├── researcher_agent.py     # ReAct agent + Tavily/scraper/YouTube tools
│   ├── script_writer_agent.py  # LCEL chain for script generation
│   └── supervisor.py           # Orchestrator / router between agents
│
├── tools/
│   ├── __init__.py
│   ├── tavily_tool.py          # Tavily web search tool
│   ├── scraper_tool.py         # BeautifulSoup scraper tool
│   └── youtube_tool.py         # YouTube transcript fetcher tool
│
├── prompts/
│   ├── __init__.py
│   ├── researcher_prompt.py    # ReAct prompt template
│   └── writer_prompt.py        # Script writer prompt template
│
├── chains/
│   ├── __init__.py
│   └── pipeline.py             # End-to-end LCEL Runnable pipeline
│
├── utils/
│   ├── __init__.py
│   ├── parser.py                # Text cleaning / JSON extraction helpers
│   └── logger.py                 # Shared logger setup
│
├── outputs/                     # Generated scripts saved here (.md)
├── logs/                        # Runtime logs saved here
├── .env.example                 # Copy to .env and fill in your keys
├── .gitignore
├── main.py                      # CLI entry point
├── requirements.txt
└── README.md
```

## Setup

```bash
git clone <repo>
cd youtube-research-agent
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env       # then fill in your keys
```

Get your keys:
- Groq: https://console.groq.com/keys
- Tavily: https://tavily.com

## Usage

```bash
python main.py "The Dark History of the Byzantine Empire"

python main.py "Why your brain sabotages your savings" \
  --tone dramatic --length 1500 \
  --instructions "Focus on behavioral economics research"
```

Output is saved as a Markdown file in `outputs/`.

## Extending

- Add more tools in `tools/` (e.g. thumbnail analyzer, trending topics tool).
- Add more agents in `agents/` (e.g. a `title_optimizer_agent.py`, `fact_checker_agent.py`) and wire them into `supervisor.py`.
- Swap `ChatGroq` model via `GROQ_MODEL` env var (e.g. `llama-3.3-70b-versatile`, `mixtral-8x7b-32768`).

## Design Notes

- **Researcher = ReAct agent, Writer = LCEL chain.** The researcher needs iterative tool calls (search → scrape → search again), which is exactly what ReAct is for. The writer is a single-shot generation task, so a plain LCEL chain avoids unnecessary agent overhead and is faster/cheaper.
- **Supervisor as a lightweight LLM router** rather than hardcoded if/else, so you can later add agents (fact-checker, title optimizer) without rewriting control flow — just extend the router's vocabulary and `PipelineStage`.
- **`handle_parsing_errors=True`** and `max_iterations`/`max_execution_time` caps on the `AgentExecutor` guard against ReAct loops or malformed action output during open-web research.

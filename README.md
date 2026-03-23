# AI Research Intelligence Agent

An AI-powered agent that retrieves, ranks, and synthesizes academic research papers from multiple sources — given a single search query.

---

## What it does

1. Takes your research query (e.g. `"news web scraping techniques"`)
2. Expands it into multiple semantic variants using an LLM
3. Searches 5 academic sources in parallel
4. Deduplicates and ranks papers by relevance
5. Extracts structured insights from each paper (problem, method, dataset, results, limitations)
6. Synthesizes trends and identifies research gaps
7. Outputs a full structured report — viewable in the UI or downloadable as Markdown

---

## API Keys Required

| Key | Required | Where to get it |
|-----|----------|-----------------|
| `CEREBRAS_API_KEY` | Yes | [cloud.cerebras.ai](https://cloud.cerebras.ai) → API Keys |
| `MONGO_URI` | Yes | Local MongoDB or [MongoDB Atlas](https://www.mongodb.com/atlas) |
| `SERPAPI_KEY` | Optional | [serpapi.com/dashboard](https://serpapi.com/dashboard) — needed for Google Scholar |
| `CORE_API_KEY` | Optional | [core.ac.uk/services/api](https://core.ac.uk/services/api) — needed for CORE source |

> Without `SERPAPI_KEY` and `CORE_API_KEY`, the agent still works using Semantic Scholar, arXiv, and OpenAlex — all free with no key required.

---

## Setup

### 1. Clone the repo

```bash
git clone https://github.com/iizsandu/research_agent.git
cd research_agent
```

### 2. Create and activate a virtual environment

```bash
python -m venv research
# Windows
research\Scripts\activate
# macOS/Linux
source research/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

```bash
cp .env.example .env
```

Edit `.env` and fill in your keys:

```env
CEREBRAS_API_KEY=csk-your-key-here
CEREBRAS_MODEL=llama3.1-8b        # or qwen-3-235b-instruct

SERPAPI_KEY=your-serpapi-key      # optional
CORE_API_KEY=your-core-key        # optional

MONGO_URI=mongodb://localhost:27017
MONGO_DB=research_agent
```

### 5. Start MongoDB

Make sure MongoDB is running locally, or set `MONGO_URI` to your Atlas connection string.

---

## Running the UI

```bash
streamlit run app.py
```

Opens at `http://localhost:8501`

---

## Running from the CLI

```bash
python -m research_agent.main "your research query"

# Save report to file
python -m research_agent.main "news web scraping techniques" --output report.md
```

---

## Available Cerebras Models

| Model | Speed | RPM |
|-------|-------|-----|
| `llama3.1-8b` | Fast | 30 |
| `qwen-3-235b-instruct` | More capable | 10 |

Set via `CEREBRAS_MODEL` in `.env` or select in the UI sidebar.

---

## Configuration

All settings are in `.env`:

| Setting | Default | Description |
|---------|---------|-------------|
| `TOP_N_PAPERS` | `20` | Papers returned in final report |
| `ADAPTER_MAX_RESULTS` | `10` | Papers fetched per source per query variant |
| `SOURCES_ENABLED` | all 5 | Comma-separated list of active sources |
| `SERPAPI_MAX_PER_RUN` | `3` | Max Google Scholar queries per run (quota protection) |
| `RETRIEVAL_WORKERS` | `3` | Parallel threads for paper retrieval |

---

## Project Structure

```
research_agent/
├── adapters/          # One adapter per academic source
├── modules/           # Pipeline stages (LLM, scoring, storage, etc.)
├── report/            # Report generator
├── config.py          # All configuration
├── models.py          # Paper and ResearchReport dataclasses
├── pipeline.py        # Main orchestrator
└── main.py            # CLI entry point
app.py                 # Streamlit UI
```

---

## Sources

| Source | Free | Key needed |
|--------|------|------------|
| Semantic Scholar | Yes | No |
| arXiv | Yes | No |
| OpenAlex | Yes | No |
| CORE | Yes | Yes |
| Google Scholar | Yes | Yes (SerpAPI) |

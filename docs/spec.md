# AI Research Intelligence Agent — Specification
**Version:** 2.0 (Final)  
**Author:** Sandip  
**Status:** Approved for Implementation

---

## 1. Objective

Build an AI-powered Research Intelligence Agent that:

- Retrieves research papers from multiple academic sources
- Expands and optimizes user queries
- Filters and ranks highly relevant papers
- Extracts structured insights using LLMs
- Synthesizes knowledge across papers
- Identifies research gaps and opportunities

---

## 2. System Overview

### 2.1 High-Level Architecture

```
User Query
    ↓
[Query Expansion Module]
    ↓
[Multi-Source Retrieval Layer]
    ↓
[Deduplication Layer]
    ↓
[Relevance Scoring Engine]
    ↓
[Paper Processing Layer]
    ↓
[LLM Extraction Engine]
    ↓
[Knowledge Storage]
    ↓
[Research Synthesizer]
    ↓
[Gap Analysis Engine]
    ↓
[Final Structured Output]
```

---

## 3. Functional Requirements

### 3.1 Input

- User query (string)
- Examples:
  - `"news web scraping techniques"`
  - `"video news extraction from TV"`

### 3.2 Output

1. **Top Papers** — Ranked list (10–30 papers)
2. **Structured Summaries** (per paper):
   - Title, Authors, Year
   - Problem, Method, Dataset, Results, Limitations
3. **Comparative Table**

   | Paper | Method | Dataset | Limitation |
   |-------|--------|---------|------------|

4. **Trends** — Common techniques, popular models, emerging approaches
5. **Research Gaps** — Unsolved problems, weaknesses, real-world limitations

---

## 4. Core Components

### 4.1 Query Expansion Module

**Purpose:** Improve recall by generating multiple semantically rich queries

**Input:** `"news scraping"`

**Output:**
```json
[
  "news article extraction NLP",
  "web scraping dynamic websites",
  "automated news crawling system",
  "content extraction from HTML"
]
```

**Implementation:** LLM-based expansion (Cerebras / Ollama)

---

### 4.2 Multi-Source Retrieval Layer

**Purpose:** Fetch papers from multiple sources

| Source | Method |
|--------|--------|
| Semantic Scholar | API |
| arXiv | API |
| OpenAlex | API |
| CORE | API |
| Google Scholar | SerpAPI |

**Architecture:** Adapter Pattern

```python
class BaseSourceAdapter:
    def search(query: str) -> List[Paper]:
        pass

class SemanticScholarAdapter(BaseSourceAdapter): ...
class ArxivAdapter(BaseSourceAdapter): ...
class OpenAlexAdapter(BaseSourceAdapter): ...
class CoreAdapter(BaseSourceAdapter): ...
class GoogleScholarAdapter(BaseSourceAdapter): ...
```

**Standard Output Format:**
```json
{
  "paper_id": "...",
  "title": "...",
  "abstract": "...",
  "authors": [],
  "year": 2023,
  "url": "...",
  "doi": "optional"
}
```

---

### 4.3 Deduplication Layer

**Purpose:** Remove duplicate papers across sources

**Strategy:**
- DOI matching (primary)
- Title similarity (fallback)

---

### 4.4 Relevance Scoring Engine

**Purpose:** Rank papers by relevance

**Method:**
1. Generate embeddings for query and abstracts
2. Compute cosine similarity

**Tech:** `sentence-transformers`

---

### 4.5 Paper Processing Layer

**Purpose:** Extract and clean full paper content

**Tools:** PyMuPDF, pdfplumber

**Output:**
```json
{
  "paper_id": "...",
  "chunks": ["chunk1", "chunk2"]
}
```

---

### 4.6 LLM Extraction Engine

**Purpose:** Extract structured insights from paper content

**Model Priority:**
1. Cerebras API
2. Ollama (fallback)

**Prompt Template:**
```
Extract:
- Problem statement
- Methodology
- Dataset used
- Key results
- Limitations

Return JSON only.
```

**Output:**
```json
{
  "problem": "...",
  "method": "...",
  "dataset": "...",
  "results": "...",
  "limitations": "..."
}
```

---

### 4.7 Knowledge Storage

**MongoDB (Primary DB)**

Collection: `papers`
```json
{
  "paper_id": "...",
  "title": "...",
  "abstract": "...",
  "year": 2023,
  "url": "...",
  "embedding": [],
  "extracted_insights": {},
  "source": "...",
  "tags": []
}
```

**Vector DB (Optional):** FAISS / Chroma  
**Purpose:** Similarity search, clustering

---

### 4.8 Research Synthesizer

**Responsibilities:**
- Combine insights across papers
- Identify patterns

**Output:**
- Common methods
- Popular datasets
- Trending approaches

---

### 4.9 Gap Analysis Engine

**Prompt:**
```
Given these research summaries:
1. What are common limitations?
2. What problems remain unsolved?
3. What improvements are needed for real-world systems?

Return structured output.
```

**Output:**
- Gap 1
- Gap 2
- Gap 3

---

## 5. Pipeline Execution Flow

1. User submits query
2. Query Expansion generates variations
3. Each query sent to all source adapters
4. Results combined
5. Deduplication applied
6. Relevance scoring performed
7. Top N papers selected
8. PDFs fetched and processed
9. LLM extracts structured insights
10. Data stored in MongoDB
11. Research synthesized
12. Gaps identified
13. Final report generated

---

## 6. Non-Functional Requirements

| Category | Requirement |
|----------|-------------|
| Performance | Handle 100+ papers/query; response < 2–3 min |
| Scalability | Modular adapters, parallel processing support |
| Reliability | Retry failed API calls, fallback LLM system |
| Data Integrity | No duplicates; unique key: `paper_id` / DOI |

---

## 7. Sample Output

**Top Papers:** Paper A, Paper B, Paper C

**Comparison Table:**

| Paper | Method | Dataset | Limitation |
|-------|--------|---------|------------|

**Trends:**
- DOM-based scraping dominant
- ASR + NLP pipelines common

**Research Gaps:**
- Lack of real-time systems
- Weak multimodal integration
- Poor handling of noisy video/audio

---

## 8. Extensions

**Advanced Features:**
- Paper clustering
- Citation graph
- Trend analysis over time

**UI Layer:**
- Streamlit dashboard
- Interactive filtering

**Automation:**
- Daily ingestion pipeline
- Scheduled updates

---

## 9. Risks & Mitigation

| Risk | Mitigation |
|------|------------|
| API limits | Caching + retries |
| Google Scholar blocking | Use SerpAPI |
| Poor PDF parsing | Multi-parser fallback |
| LLM hallucination | Structured prompts |

---

## 10. Success Criteria

- ≥ 80% relevant paper retrieval
- Accurate structured extraction
- Meaningful research gap identification
- Reusable across domains

---

## 11. Tech Stack

| Layer | Technology |
|-------|------------|
| Backend | Python |
| APIs | Semantic Scholar, arXiv, OpenAlex, CORE, SerpAPI |
| NLP | sentence-transformers |
| LLM | Cerebras + Ollama |
| DB | MongoDB |
| Vector DB | FAISS / Chroma |
| Parsing | PyMuPDF |

---

## 12. Design Principles

This system must be:
- Modular
- Scalable
- Deterministic + LLM hybrid
- NOT a chatbot

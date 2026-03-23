# AI Research Intelligence Agent — Requirements
**Version:** 2.0  
**Author:** Sandip

---

## Functional Requirements

### FR-01: Query Expansion
- The system SHALL accept a plain-text user query
- The system SHALL use an LLM (Cerebras or Ollama) to generate 3–6 semantically related query variants
- Expanded queries SHALL improve recall across diverse paper sources

### FR-02: Multi-Source Retrieval
- The system SHALL retrieve papers from: Semantic Scholar, arXiv, OpenAlex, CORE, Google Scholar (via SerpAPI)
- Each source SHALL be implemented as an independent adapter conforming to `BaseSourceAdapter`
- Each adapter SHALL return papers in the standard `Paper` schema (paper_id, title, abstract, authors, year, url, doi)

### FR-03: Deduplication
- The system SHALL deduplicate papers using DOI matching as the primary strategy
- Title similarity SHALL be used as a fallback when DOI is unavailable
- The output of this stage SHALL contain only unique papers

### FR-04: Relevance Scoring
- The system SHALL embed the user query and each paper abstract using `sentence-transformers`
- The system SHALL rank papers by cosine similarity to the query
- The system SHALL return the top N papers (configurable, default: 20)

### FR-05: Paper Processing
- The system SHALL attempt to fetch and parse the full PDF for each top-ranked paper
- PDF parsing SHALL use PyMuPDF as primary and pdfplumber as fallback
- Parsed content SHALL be chunked for LLM processing

### FR-06: LLM Extraction
- The system SHALL extract structured insights from each paper using an LLM
- Extraction SHALL target: problem, methodology, dataset, results, limitations
- Output SHALL be valid JSON
- Cerebras API SHALL be the primary LLM; Ollama SHALL be the fallback

### FR-07: Knowledge Storage
- The system SHALL persist all papers and extracted insights to MongoDB
- Each document SHALL include: paper_id, title, abstract, year, url, embedding, extracted_insights, source, tags
- paper_id or DOI SHALL serve as the unique key to prevent duplicates

### FR-08: Research Synthesis
- The system SHALL aggregate extracted insights across all processed papers
- The synthesizer SHALL identify common methods, popular datasets, and trending approaches

### FR-09: Gap Analysis
- The system SHALL prompt an LLM with aggregated summaries to identify research gaps
- Output SHALL be a structured list of unsolved problems, limitations, and improvement opportunities

### FR-10: Final Report
- The system SHALL produce a final structured report containing:
  - Ranked paper list
  - Per-paper structured summaries
  - Comparative table (Paper | Method | Dataset | Limitation)
  - Trends section
  - Research gaps section

---

## Non-Functional Requirements

### NFR-01: Performance
- The full pipeline SHALL complete within 2–3 minutes for a standard query
- The system SHALL handle 100+ papers per query run

### NFR-02: Scalability
- All source adapters SHALL be independently deployable and replaceable
- The pipeline SHALL support parallel execution of adapter queries

### NFR-03: Reliability
- All external API calls SHALL implement retry logic with exponential backoff
- LLM calls SHALL fall back from Cerebras to Ollama on failure

### NFR-04: Data Integrity
- No duplicate papers SHALL be stored in MongoDB
- Unique constraint SHALL be enforced on paper_id / DOI

### NFR-05: Modularity
- Each component (query expansion, retrieval, dedup, scoring, extraction, storage, synthesis, gap analysis) SHALL be independently testable and replaceable

---

## Configuration Requirements

| Parameter | Description | Default |
|-----------|-------------|---------|
| `TOP_N_PAPERS` | Number of papers to process after scoring | 20 |
| `SOURCES_ENABLED` | List of active source adapters | all |
| `LLM_PRIMARY` | Primary LLM provider | cerebras |
| `LLM_FALLBACK` | Fallback LLM provider | ollama |
| `EMBEDDING_MODEL` | sentence-transformers model name | `all-MiniLM-L6-v2` |
| `MONGO_URI` | MongoDB connection string | required |
| `SERPAPI_KEY` | SerpAPI key for Google Scholar | required |
| `CEREBRAS_API_KEY` | Cerebras API key | required |

---

## Out of Scope (v2.0)

- Real-time streaming of results
- User authentication / multi-tenancy
- Citation graph generation (planned for extension)
- Streamlit UI (planned for extension)
- Scheduled/automated ingestion (planned for extension)

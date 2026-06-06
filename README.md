# 🦊 GitBot – GitLab Handbook RAG Assistant

GitBot is a Retrieval-Augmented Generation (RAG) chatbot that enables users to ask natural language questions about GitLab's handbook, culture, engineering practices, hiring processes, release workflows, and company policies.

The system crawls GitLab's public handbook "What's New" and "Releases" pages, generates semantic embeddings, stores them in AstraDB, and retrieves the most relevant context to generate grounded responses using Gemini.

## Features

-  Semantic search over GitLab Handbook content
-  Retrieval-Augmented Generation (RAG)
-  Guardrails to detect out-of-scope and unsafe queries
-  AstraDB vector search for fast retrieval
-  Gemini-powered answer generation
-  Automated handbook and release-note crawling
-  Custom GitLab-inspired Streamlit UI
-  Source attribution for every generated response

---

## Architecture

```text
User Query
     │
     ▼
Guardrails
     │
     ▼
Retriever (AstraDB Vector Search)
     │
     ▼
Prompt Construction
     │
     ▼
Gemini Generation
     │
     ▼
Grounded Response + Sources
```

---

## Project Structure

```text
your-project/
├── app.py
├── requirements.txt
├── .env
├── .gitignore
├──  readme.md

├── .streamlit/
│   └── config.toml

├── rag/
│   ├── __init__.py
│   ├── config.py
│   ├── clients.py
│   ├── retriever.py
│   ├── prompt.py
│   ├── generator.py
│   ├── guardrails.py
│   └── pipeline.py

├── scripts/
│   ├── createAstraCollection.py
│   ├── dataExtractor.py
│   ├── generateEmbeddings.py
│   ├── handbookCrawler.py
│   ├── handbookUrlExtractor.py
│   ├── mountDrive.py
│   ├── UploadEmbeddings.py
│   └── WhatsNewCrawler.py

└── data/
    ├── extracted_json/
    │   └── 4500+ structured JSON documents
    ├── handbook_urls.txt
    ├── failed_urls.txt
    └── whats_new_urls.txt
```

---

## Data Collection Pipeline

The knowledge base is built from:

### GitLab Handbook

- Leveraged GitLab's public sitemap to efficiently discover handbook URLs
- Extracted and processed handbook content into structured JSON documents for chunking and embedding generation
- Avoided full-site crawling where sitemap coverage was available, reducing crawl time and complexity


### GitLab What's New and Releases

- Developed a custom crawler to discover GitLab "What's New" and release-note URLs
- Extracted and processed the content into structured JSON documents for chunking and embedding generation
- Incorporated release updates and feature announcements into the knowledge base


### Scale

The knowledge base was built from:

- Thousands of GitLab handbook pages
- GitLab release notes and "What's New" announcements
- 4,500+ structured JSON documents generated for chunking and embedding

---

## Embedding Pipeline

To accelerate preprocessing and embedding generation:

- Document chunking was performed on Google Colab.
- Embeddings were generated using GPU-backed Colab runtimes.
- Generated embeddings were uploaded to AstraDB for vector search.

Using Colab GPUs significantly reduced the time required to process thousands of handbook documents and generate embeddings compared to running the pipeline locally.

---

## Tech Stack

### Frontend

- Streamlit

### LLM

- Gemini

### Vector Database

- AstraDB

### Embeddings

- BGE Embedding Model

### Data Processing

- Python
- BeautifulSoup
- aiohttp

### Retrieval

- Semantic Vector Search
- Retrieval-Augmented Generation (RAG)

---

## Setup

### Clone Repository

```bash
git clone <repository-url>
cd your-project
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Environment Variables

Create a `.env` file:

```env
GEMINI_API_KEY=your_key
ASTRA_ENDPOINT=your_endpoint
ASTRA_TOKEN=your_token

```

### Run Application

```bash
streamlit run app.py
```

---

## Example Questions

- What are GitLab's core values?
- How does GitLab handle code reviews?
- What is GitLab's approach to remote work?
- How does GitLab conduct performance reviews?
- What is GitLab's release process?
- How does GitLab approach hiring and onboarding?

---

## Future Improvements

- Multi-chat conversation history
- Multi-language support
- Hybrid retrieval (BM25 + Vector Search)
- Voice Interface Integration
- Automated Data Updates
- Streaming responses
- Conversation memory
- Citation highlighting within responses

---

## Tech Highlights

- Crawled and processed thousands of GitLab handbook and release pages.
- Generated embeddings for 4,500+ documents using GPU-accelerated Google Colab pipelines.
- Implemented semantic retrieval using AstraDB vector search.
- Built a complete Retrieval-Augmented Generation (RAG) pipeline with guardrails and source attribution.
- Developed a custom GitLab-inspired Streamlit interface for an improved user experience.

---

## Disclaimer

Responses are generated using retrieved GitLab handbook documentation, release notes, and "What's New" content indexed by the system. The knowledge base includes content available up to June 3, 2026. Users should refer to official GitLab resources for the most up-to-date and authoritative information.
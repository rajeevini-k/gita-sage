
# GitaSage

### An AI-Powered Bhagavad Gita Question-Answering System

GitaSage is a Python-based Retrieval-Augmented Generation (RAG) application that answers natural-language questions using the teachings of the Bhagavad Gita.

It combines semantic search with grounded language generation to retrieve relevant Bhagavad Gita verses and generate context-aware explanations based on the retrieved content.

The application is designed to run through a Python command-line interface. It does not require a website, frontend, or web hosting.

The project focuses on building a reproducible, testable, and evaluable AI/ML pipeline rather than a simple chatbot.

---

## 1. Problem Statement

Traditional keyword-based searches may fail to identify relevant Bhagavad Gita verses when users ask questions in natural language.

For example, a user asking:

> How can I remain calm during difficult situations?

may need teachings related to equanimity, self-control, and detachment, even if those exact words do not appear in the verse.

GitaSage addresses this problem through semantic retrieval and context-grounded answer generation.

## 2. Project Objectives

- Build a semantic search system over the selected source's 701 Bhagavad Gita verse records.
- Generate vector embeddings for the verse dataset.
- Retrieve relevant verses using cosine similarity.
- Generate explanations using a language model.
- Ground generated responses in retrieved verses.
- Evaluate retrieval quality and generation reliability.
- Compare model and retrieval configurations.
- Analyze errors, limitations, and failure cases.
- Implement automated tests and reproducible workflows.

## 3. Technology Stack

| Component | Technology |
|---|---|
| Programming language | Python |
| Development environment | Google Colab |
| Application interface | Python command line |
| Dataset | Bhagavad Gita Sanskrit corpus (701 records) |
| Embedding model | `sentence-transformers/all-MiniLM-L6-v2` |
| Embedding dimension | 384 |
| Generation model | `Qwen/Qwen2.5-0.5B-Instruct` |
| Retrieval | Cosine similarity |
| ML libraries | Sentence Transformers, Transformers |
| Data processing | Pandas, NumPy |
| Evaluation | Scikit-learn, custom metrics |
| Testing | Pytest |
| Version control | Git and GitHub |

## 4. System Architecture

The intended application follows this pipeline:

1. Load the Bhagavad Gita verse dataset.
2. Validate and preprocess verse records.
3. Generate embeddings using the selected embedding model.
4. Store embeddings and associated verse metadata.
5. Convert a user's question into an embedding.
6. Retrieve the most relevant verses using cosine similarity.
7. Pass the retrieved context to the generation model.
8. Generate an explanation grounded in the retrieved verses.
9. Check answer grounding and evaluate system performance.

## 5. Dataset

The initial dataset is sourced from:

**Repository:** https://github.com/gita/gita

The selected source snapshot contains:

| Resource | Records |
|---|---:|
| Sanskrit verses | 701 |
| Chapters | 18 |

The processed dataset contains 11 fields, including:

- Verse and chapter identifiers
- Verse references
- Sanskrit text
- Transliteration
- Word meanings
- Chapter names and summaries
- Retrieval text

The original JSON files are preserved separately from the processed dataset.

Dataset provenance, source checksums, preprocessing methodology, and validation details are documented in [`docs/dataset.md`](docs/dataset.md).

**Important:** The 701-record count follows the selected source's numbering convention. It is not a claim that all Bhagavad Gita editions use the same verse count.

## 6. Evaluation Strategy

### Retrieval Evaluation

The retrieval pipeline will be evaluated using:

- Hit Rate@K
- Mean Reciprocal Rank (MRR@K)
- Retrieval relevance analysis

### Generation Evaluation

The generation pipeline will be evaluated using:

- Context relevance
- Groundedness
- Unsupported claim detection
- Response quality
- Failure-case analysis

### Experimental Comparison

Different retrieval and model configurations will be compared using consistent evaluation queries.

Actual experimental results will be documented after implementation and execution.

## 7. Project Structure

```text
gita-sage/
├── artifacts/
│   ├── embeddings/
│   └── indexes/
├── configs/
├── data/
│   ├── raw/
│   └── processed/
├── docs/
│   ├── architecture.md
│   └── dataset.md
├── evaluation/
├── notebooks/
├── results/
├── src/
│   └── gitasage/
│       ├── __init__.py
│       └── preprocessing.py
├── tests/
│   └── test_preprocessing.py
├── .gitignore
├── requirements.txt
└── README.md

# GitaSage

### An AI-Powered Bhagavad Gita Question-Answering System

GitaSage is a Python-based Retrieval-Augmented Generation (RAG)
application that answers questions using the teachings of the
Bhagavad Gita.

It combines semantic search with grounded language generation
to retrieve relevant Bhagavad Gita verses and generate
context-aware explanations based on the retrieved content.

The project focuses on building a reproducible and evaluable
AI/ML pipeline rather than a simple chatbot.

---

## 1. Problem Statement

Traditional keyword-based searches may fail to identify relevant
Bhagavad Gita verses when users ask questions in natural language.

For example, a user asking:

"How can I remain calm during difficult situations?"

may need teachings related to equanimity, self-control, and
detachment, even if those exact words do not appear in the verse.

GitaSage addresses this problem through semantic retrieval and
context-grounded answer generation.

## 2. Project Objectives

- Build a semantic search system over 701 Bhagavad Gita verses.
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
| Dataset | Bhagavad Gita - 701 verses |
| Embedding model | all-MiniLM-L6-v2 |
| Embedding dimension | 384 |
| Generation model | Qwen2.5-0.5B-Instruct |
| Retrieval | Cosine similarity |
| ML libraries | Sentence Transformers, Transformers |
| Data processing | Pandas, NumPy |
| Evaluation | Scikit-learn, custom metrics |
| Testing | Pytest |
| Version control | Git and GitHub |

## 4. System Architecture

The intended application follows this pipeline:

1. Load the 701-verse Bhagavad Gita dataset.
2. Validate and preprocess verse records.
3. Generate embeddings using all-MiniLM-L6-v2.
4. Store embeddings and associated verse metadata.
5. Convert a user's question into an embedding.
6. Retrieve the most relevant verses using cosine similarity.
7. Pass the retrieved context to Qwen2.5-0.5B-Instruct.
8. Generate an explanation grounded in the retrieved verses.
9. Check answer grounding and evaluate system performance.

## 5. Evaluation Strategy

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

Different retrieval and model configurations will be
compared using consistent evaluation queries.

Actual experimental results will be documented after
implementation and execution.

## 6. Project Structure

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
├── evaluation/
├── notebooks/
├── results/
├── src/
│   └── gitasage/
├── tests/
├── .gitignore
├── requirements.txt
└── README.md
```

## 7. Project Status

The project is being developed incrementally.

| Phase | Description | Status |
|---|---|---|
| 1 | Repository and project structure | In progress |
| 2 | Dataset acquisition and validation | Planned |
| 3 | Embedding pipeline | Planned |
| 4 | Semantic retrieval | Planned |
| 5 | Retrieval evaluation | Planned |
| 6 | Grounded generation | Planned |
| 7 | Model and configuration comparison | Planned |
| 8 | Error analysis | Planned |
| 9 | Automated testing | Planned |
| 10 | Final documentation and submission | Planned |

## 8. Reproducibility

The project will maintain:

- Centralized model configurations.
- Explicit dependency management.
- Dataset validation checks.
- Reusable Python modules.
- Consistent evaluation queries.
- Recorded experimental results.
- Automated tests.

## 9. Limitations and Responsible Use

GitaSage is an experimental AI/ML project.

Generated explanations may contain inaccuracies or
misinterpretations. Responses should be checked against
the original Bhagavad Gita verses.

The system is intended as a study and exploration tool,
not as a replacement for authoritative translations,
scholarly interpretation, or personal guidance.

## 10. Future Scope

Potential improvements include:

- Multilingual question answering.
- Improved retrieval and reranking.
- Additional embedding model comparisons.
- Better grounding verification.
- Expanded evaluation datasets.

---

**Project:** GitaSage
**Repository:** https://github.com/rajeevini-k/gita-sage

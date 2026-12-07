# GitaSage - System Architecture

## 1. Overview

GitaSage follows a Retrieval-Augmented Generation (RAG)
architecture.

The system retrieves relevant Bhagavad Gita verses using
semantic similarity and supplies the retrieved content
to a language model for grounded answer generation.

## 2. Architecture Components

### 2.1 Dataset Layer

- Contains 701 Bhagavad Gita verses.
- Stores verse identifiers and available text fields.
- Acts as the knowledge source for retrieval.

### 2.2 Preprocessing Layer

- Loads and validates the dataset.
- Checks missing values and duplicate records.
- Normalizes text where necessary.
- Preserves chapter and verse references.

### 2.3 Embedding Layer

Baseline model:

sentence-transformers/all-MiniLM-L6-v2

Responsibilities:

- Convert each verse into a numerical vector.
- Generate embeddings for user questions.
- Produce 384-dimensional representations.
- Save embeddings for reproducible retrieval.

### 2.4 Retrieval Layer

Baseline retrieval method: cosine similarity.

Responsibilities:

- Compare question embeddings with verse embeddings.
- Calculate similarity scores.
- Rank verses by relevance.
- Return the top-K verse records.

### 2.5 Generation Layer

Baseline model:

Qwen/Qwen2.5-0.5B-Instruct

Responsibilities:

- Accept the user question.
- Receive retrieved verse context.
- Generate a relevant explanation.
- Include supporting chapter and verse references.
- Avoid presenting unsupported interpretations as established facts.

### 2.6 Grounding and Validation Layer

The system will implement checks for:

- Whether retrieved context is available.
- Whether the answer includes supporting verse references.
- Whether claims are supported by retrieved context.
- Whether the system handles insufficient context appropriately.

These checks are safeguards, not proof that every generated
statement is factually correct.

## 3. End-to-End Data Flow

1. Load the validated Bhagavad Gita dataset.
2. Preprocess the verse records.
3. Generate embeddings for all verse records.
4. Store embeddings and verse metadata.
5. Accept a question through the Python command line.
6. Generate an embedding for the question.
7. Calculate cosine similarity against verse embeddings.
8. Retrieve the highest-ranking verses.
9. Construct a prompt containing the question and retrieved context.
10. Generate an explanation using Qwen.
11. Apply grounding and response validation checks.
12. Display the answer and supporting verse references.

## 4. Model Responsibilities

| Model | Responsibility |
|---|---|
| all-MiniLM-L6-v2 | Semantic representation |
| Qwen2.5-0.5B-Instruct | Contextual answer generation |

The embedding model and generation model have separate
responsibilities and will be evaluated accordingly.

## 5. Evaluation Architecture

Retrieval evaluation and generation evaluation will be
performed separately.

### Retrieval Evaluation

- Hit Rate@K
- Mean Reciprocal Rank
- Relevance analysis
- Configuration comparison

### Generation Evaluation

- Context relevance
- Groundedness checks
- Unsupported claim analysis
- Response quality
- Error analysis

## 6. Reproducibility

The project will use:

- Centralized model configurations.
- Version-controlled Python source code.
- Dataset validation.
- Consistent evaluation queries.
- Recorded experiment results.
- Automated tests.

## 7. Known Limitations

- Semantic similarity does not guarantee theological relevance.
- A retrieved verse may be relevant but insufficient to answer a question.
- Small language models may produce inaccurate interpretations.
- Grounding checks cannot guarantee complete factual correctness.
- Dataset translation and interpretation quality affect system output.

## 8. Implementation Status

This document describes the intended architecture.
Individual components will be marked as implemented only
after their functionality has been developed and verified.

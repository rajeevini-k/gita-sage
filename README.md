# GitaSage

### A Python-Based Bhagavad Gita Question-Answering System

GitaSage is a Python-based semantic retrieval and evidence-synthesis application that answers natural-language questions using a selected Bhagavad Gita verse dataset.

It retrieves relevant verses using sentence embeddings and cosine similarity, then constructs answers from a manually curated evidence map. Every answer includes supporting verse references.

The application runs through an interactive Python command-line interface. It does not require a website, frontend, API server, or web hosting.

## 1. Problem Statement

Keyword-based searches can fail to identify relevant Bhagavad Gita verses when users ask questions in natural language. GitaSage addresses this through semantic retrieval and evidence-based answer synthesis.

## 2. Project Objectives

- Prepare and validate a Bhagavad Gita verse dataset.
- Generate English-focused sentence embeddings.
- Retrieve relevant verses using cosine similarity.
- Construct answers using mapped source evidence.
- Display supporting verse references.
- Handle questions with insufficient mapped evidence.
- Evaluate retrieval quality and document limitations.
- Implement automated tests and a Python CLI.

## 3. Technology Stack

| Component | Technology |
|---|---|
| Language | Python |
| Environment | Google Colab |
| Interface | Python CLI |
| Dataset | Selected Bhagavad Gita source snapshot |
| Embedding model | `sentence-transformers/all-MiniLM-L6-v2` |
| Embedding dimension | 384 |
| Retrieval | Cosine similarity |
| Answer synthesis | Curated evidence mapping |
| Data processing | Pandas, NumPy |
| ML libraries | Sentence Transformers, scikit-learn |
| Testing | Pytest |
| Version control | Git and GitHub |

Qwen2.5-0.5B-Instruct was experimentally evaluated for answer generation. Its initial outputs were not sufficiently grounded, so it is not used by the default CLI answer path.

## 4. System Architecture

1. Load the selected source dataset.
2. Preprocess and validate verse records.
3. Generate English-focused verse embeddings.
4. Encode the user question.
5. Retrieve the top five verses using cosine similarity.
6. Match retrieved verse references against the curated evidence map.
7. Construct an answer from available mapped evidence.
8. Display the answer, supporting references, and grounding status.

## 5. Dataset

Source repository: https://github.com/gita/gita

The selected source snapshot contains 701 verse records and 18 chapters. This count follows the selected source numbering convention and is not a universal verse count across all editions.

The processed dataset contains 11 fields, including verse references, Sanskrit text, transliteration, word meanings, chapter metadata, and retrieval text.

Dataset provenance, checksums, preprocessing, and validation are documented in [docs/dataset.md](docs/dataset.md).

## 6. Retrieval Evaluation

The project retains its original three-query benchmark as a historical baseline and has expanded evaluation to 15 development queries covering multiple topics.

The expanded benchmark was used to compare two embedding models:

| Metric | MiniLM | BGE |
|---|---:|---:|
| Precision@5 | 0.5200 | 0.2133 |
| Recall@5 | 0.5103 | 0.2190 |
| Mean Reciprocal Rank | 0.9000 | 0.3800 |

The selected retrieval model remains `sentence-transformers/all-MiniLM-L6-v2`.

**Evaluation limitation:** The 15-query benchmark is a development benchmark. Some relevance judgments were added after inspecting retrieval results. These metrics are useful for development comparisons but are not independent held-out test results or general performance guarantees.

Detailed results and experiment artifacts are stored under `evaluation/`.

## 7. Answer Synthesis and Limitations

- Answers are constructed from a manually curated mapping of selected verse references to explanatory statements.
- Retrieved verses without a mapping are not silently converted into generated claims.
- If no retrieved verse has mapped evidence, the system returns an insufficient-evidence response.
- The evidence map is limited and is not a complete interpretation of the Bhagavad Gita.
- Source word meanings are lexical glosses, not independently verified theological commentary.
- Semantic similarity does not guarantee that a retrieved verse fully answers the question.
- Evidence-based synthesis reduces unrestricted generation but does not establish theological authority or eliminate all interpretation errors.

See [docs/generation.md](docs/generation.md) for the answer synthesis design and model experiment notes.

## 8. Setup and Reproducibility

Generated datasets and embedding artifacts are excluded from Git.
Recreate them from the verified source snapshot using:

```bash
pip install -r requirements.txt
python scripts/build_assets.py
```

The script verifies source JSON checksums, preprocesses the 701 verses,
generates normalized MiniLM embeddings, creates aligned metadata,
and writes an embedding manifest.

Generated files:

- `data/processed/verses.csv`
- `artifacts/embeddings/verse_embeddings_english_v1.npy`
- `artifacts/embeddings/embedding_metadata_english_v1.csv`
- `artifacts/embeddings/embedding_manifest_english_v1.json`

The embedding model is downloaded automatically on first use.
Asset generation uses CPU.

## 9. Run the Application

From the project root, run:

```bash
PYTHONPATH=src python -m gitasage.cli
```

Enter a question when prompted. Type `exit` or `quit` to close the application.

The first run may download the embedding model if it is not already cached.

## 10. Testing

Run the automated test suite from the project root:

```bash
PYTHONPATH=src python -m pytest tests/ -v
```

Latest verified result: **45 tests passed**.

The tests cover preprocessing, embedding validation, semantic retrieval, evidence synthesis, and CLI behaviour.

## 11. Project Structure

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
│   ├── dataset.md
│   ├── embedding.md
│   ├── retrieval.md
│   └── generation.md
├── evaluation/
├── notebooks/
├── results/
├── scripts/
│   └── build_assets.py
├── src/gitasage/
│   ├── preprocessing.py
│   ├── embedding.py
│   ├── retrieval.py
│   ├── generation.py
│   ├── qa.py
│   └── cli.py
├── tests/
├── .gitignore
├── requirements.txt
└── README.md
```

## 12. Implementation Status

| Phase | Work | Status |
|---|---|---|
| 1 | Repository setup and architecture documentation | Complete |
| 2 | Dataset acquisition, preprocessing, and validation | Complete |
| 3 | English-focused embeddings and semantic retrieval | Complete |
| 4 | Evidence-based answer synthesis and Python CLI | Implemented and tested |
| 5 | Expanded retrieval evaluation and embedding model comparison | Development evaluation completed; further validation needed |
| 6 | Expanded evidence map, reproducible asset generation, and end-to-end CLI validation | Implemented and tested; formal answer-quality evaluation remains future work |

## 13. Technical Documentation

- [Dataset Preparation](docs/dataset.md)
- [System Architecture](docs/architecture.md)
- [Embedding Pipeline](docs/embedding.md)
- [Semantic Retrieval](docs/retrieval.md)
- [Answer Synthesis](docs/generation.md)

## 14. Experimental Evaluation

GitaSage includes experiments covering clustering, retrieval error analysis, similarity metric ablation and a PyTorch neural retrieval experiment.

Detailed methodology, results and limitations are documented in [`docs/experiments.md`](docs/experiments.md).

| Experiment | Main Result |
|---|---|
| KMeans clustering | Best silhouette score: 0.114526 at K=2 |
| Retrieval error analysis | 38 relevant verses missed across 15 queries |
| Cosine vs Euclidean | Identical retrieval metrics on normalized embeddings |
| PyTorch projection | Underperformed the MiniLM baseline |

The MiniLM model remains the selected retrieval baseline.

## 15. MLflow Tracking

MLflow was used to track five experiment runs under `GitaSage_Experiments`.

Tracked runs include KMeans clustering, cosine ablation, Euclidean ablation, MiniLM baseline and PyTorch projection.

The local tracking database is `mlflow.db` and is excluded from Git.

Start the MLflow interface from the project root:

```bash
mlflow ui --backend-store-uri sqlite:///mlflow.db
```

## 16. Docker Containerization

Docker configuration is provided through `Dockerfile`, `.dockerignore` and `scripts/docker-entrypoint.sh`.

Build and run commands:

```bash
docker build -t gitasage .
docker run --rm -it gitasage
```

**Validation status:** Docker configuration has been prepared. An actual Docker image build and runtime test remain pending because Docker is unavailable in the Google Colab environment.

## 17. Sample CLI Usage

Run GitaSage from the project root:

```bash
PYTHONPATH=src python -m gitasage.cli
```

The application accepts a user question and retrieves relevant Bhagavad Gita verses using semantic similarity.

The current answer synthesis is evidence-based and deterministic. Experimental generative functionality is separate from the primary retrieval workflow.

## 18. Evaluation Limitations and Future Work

- The retrieval benchmark contains 15 development queries and is not an independent external test set.
- Some relevant verses fall outside the top-five retrieval cutoff.
- KMeans produced a low silhouette score, indicating weak cluster separation.
- The PyTorch projection experiment did not outperform the MiniLM baseline.
- Docker configuration still requires an external build and runtime validation.
- Further evaluation should use a larger independently curated benchmark and additional relevance judgments.

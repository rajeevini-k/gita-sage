# GitaSage - System Architecture

## 1. Overview

GitaSage uses semantic retrieval followed by evidence-based answer synthesis. It retrieves relevant Bhagavad Gita verses using sentence embeddings and cosine similarity, then constructs an answer from a manually curated evidence map.

The default application does not use unrestricted language-model generation.

## 2. Architecture Components

### 2.1 Dataset Layer

- Selected source snapshot containing 701 verse records and 18 chapters.
- Stores verse identifiers, references, Sanskrit text, transliteration, and word meanings.
- Provides the source records used by preprocessing and retrieval.

### 2.2 Preprocessing Layer

- Loads raw verse and chapter data.
- Validates required fields and duplicate identifiers.
- Cleans text and preserves canonical verse references.
- Produces the processed CSV dataset.

Module: `src/gitasage/preprocessing.py`

### 2.3 Embedding Layer

Model: `sentence-transformers/all-MiniLM-L6-v2`

- Builds English-focused text representations.
- Uses transliteration as a fallback when an English gloss is unavailable.
- Produces normalized 384-dimensional vectors.
- Saves embedding metadata and manifests.

Module: `src/gitasage/embedding.py`

### 2.4 Retrieval Layer

Method: cosine similarity.

- Encodes a user query.
- Compares the query vector with verse vectors.
- Ranks candidate verses.
- Returns the top-K verse records and associated metadata.

Module: `src/gitasage/retrieval.py`

### 2.5 Answer Synthesis Layer

The default answer path uses a curated evidence map in `src/gitasage/generation.py`.

- Receives the question and retrieved verse context.
- Looks up mapped statements using canonical verse references.
- Constructs an answer from available evidence statements.
- Preserves supporting verse references.
- Reports unmapped references.
- Returns an insufficient-evidence response when no retrieved reference is mapped.

This is deterministic evidence synthesis, not free-form LLM generation.

### 2.6 QA Orchestration Layer

Module: `src/gitasage/qa.py`

- Validates the question.
- Calls semantic retrieval.
- Passes retrieved context to evidence synthesis.
- Combines the answer and retrieval metadata into one result.

### 2.7 Command-Line Interface

Module: `src/gitasage/cli.py`

- Loads the embedding model and local data artifacts once.
- Accepts repeated natural-language questions.
- Displays answers and supporting verse references.
- Supports `exit` and `quit` commands.
- Handles resource-loading and question-processing errors.

## 3. End-to-End Data Flow

```text
Selected Bhagavad Gita Source
          |
          v
Dataset Preprocessing
          |
          v
English-Focused Text Representation
          |
          v
Sentence Transformer Embeddings
          |
          v
Stored Verse Vectors and Metadata
          |
          v
User Question (CLI)
          |
          v
Query Embedding
          |
          v
Cosine Similarity Retrieval
          |
          v
Top-K Retrieved Verses
          |
          v
Curated Evidence Mapping
          |
          v
Evidence-Based Answer
          |
          v
Answer and Verse References
```

## 4. Model Experiment

`Qwen/Qwen2.5-0.5B-Instruct` was loaded and experimentally evaluated for answer generation.

Initial outputs included claims not sufficiently supported by retrieved context. The model was therefore not selected for the default answer path. The current CLI does not require loading Qwen.

The sentence-transformer model remains responsible for semantic representation and retrieval.

## 5. Evaluation

### Retrieval

- Precision@5
- Recall@5
- Mean Reciprocal Rank
- Relevance analysis

The project has an expanded 15-query development benchmark. It is used for retrieval analysis and model comparison. Some relevance judgments were informed by earlier retrieval diagnostics, so it is not an independent held-out test set.

### Answer Synthesis

- Presence of mapped evidence.
- Preservation of supporting references.
- Insufficient-evidence handling.
- Manual review of answer relevance and wording.

The current evidence map is limited. Passing software tests does not prove that every interpretation is complete or authoritative.

## 6. Reproducibility

- Source data provenance and SHA-256 checksums are recorded.
- Preprocessing and retrieval logic are implemented in Python modules.
- `scripts/build_assets.py` recreates the processed dataset and embedding artifacts.
- Embedding manifests record artifact information and integrity checksums.
- Generated data and embedding artifacts are kept out of Git.
- The asset-generation script was verified against the original embedding checksum.
- Automated tests validate core components.

To rebuild the assets from the project root:

```bash
pip install -r requirements.txt
python scripts/build_assets.py
```

## 7. Known Limitations

- The selected dataset contains 701 records under its source numbering convention.
- The embedding model may retrieve semantically related but insufficient verses.
- The manually curated evidence map covers only selected references.
- Source word meanings are lexical glosses and may not convey every interpretive nuance.
- The answer synthesis system does not independently verify theological interpretations.
- The expanded 15-query benchmark is development data, not an independent held-out test set.
- Some relevance judgments were added after inspecting retrieval results.
- Retrieval metrics are not generalizable performance guarantees.

## 8. Implementation Status

| Component | Status |
|---|---|
| Dataset acquisition | Implemented |
| Preprocessing and validation | Implemented and tested |
| Embedding generation | Implemented and tested |
| Semantic retrieval | Implemented and tested |
| Retrieval evaluation | 15-query development benchmark completed |
| Embedding model comparison | MiniLM selected over experimental BGE |
| Evidence-based answer synthesis | Implemented and tested |
| Interactive Python CLI | Implemented and tested |
| Automated test suite | 45 tests passing |
| Expanded evidence map | Implemented and tested; formal answer-quality evaluation remains future work |

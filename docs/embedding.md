# GitaSage - Embedding Pipeline

## 1. Objective

The embedding pipeline converts Bhagavad Gita verse content into
numerical vector representations.

These vectors allow GitaSage to identify verses that are semantically
relevant to a user's question.

## 2. Dataset

- Source: Gita repository
- Total verse records: 701
- Chapters: 18
- Embedding model: sentence-transformers/all-MiniLM-L6-v2
- Embedding dimension: 384
- Maximum sequence length: 256 tokens

The count of 701 follows the selected source dataset convention.

## 3. Embedding Model

GitaSage uses the Sentence Transformers model:

sentence-transformers/all-MiniLM-L6-v2

The model converts text into dense numerical vectors.

Each verse is represented by a vector containing 384 dimensions.

## 4. Text Representation Experiment

Different text representations were examined:

1. Original retrieval text
2. Complete word meanings
3. English meanings extracted from word meanings
4. Chapter information combined with English meanings

The experiments indicated that English meanings provided better
retrieval results for the initial English-language evaluation queries.

Therefore, the English-focused representation was selected as the
current baseline.

## 5. English Meaning Extraction

English meanings are extracted from the word_meanings field.

The extraction separates individual entries and retains the English
meaning after the dash separator.

A fallback mechanism is used when English meanings are unavailable.

For example, verse 11.19 contains transliteration without English
glosses in the selected source field.

For this verse, transliteration is used as the embedding text.

Current representation statistics:

- Total verses: 701
- English meaning representations: 700
- Transliteration fallbacks: 1
- Average token count: approximately 32.62
- Maximum token count: 68
- Verses exceeding 256 tokens: 0

## 6. Embedding Generation

Embeddings are generated in batches.

The generated vectors are:

- Stored as NumPy arrays
- Converted to float32
- Checked for finite values
- Normalized for cosine similarity retrieval

Expected embedding matrix shape:

(701, 384)

## 7. Artifact Storage

Generated artifacts are stored locally under:

artifacts/embeddings/

Current English-focused baseline artifacts:

- verse_embeddings_english_v1.npy
- embedding_metadata_english_v1.csv
- embedding_manifest_english_v1.json

The embedding artifacts are excluded from Git because they can be
recreated using the documented pipeline.

## 8. Reproducibility

The complete asset-generation workflow is implemented in:

`scripts/build_assets.py`

Run it from the project root:

```bash
pip install -r requirements.txt
python scripts/build_assets.py
```

The script:

1. Verifies the source dataset checksums.
2. Rebuilds the processed 701-verse dataset.
3. Extracts English meanings, using transliteration as a fallback.
4. Validates embedding text and token limits.
5. Generates normalized MiniLM embeddings on CPU in batches of 32.
6. Creates aligned seven-column metadata.
7. Saves an embedding manifest and embedding checksum.

The generated baseline artifacts are:

- `artifacts/embeddings/verse_embeddings_english_v1.npy`
- `artifacts/embeddings/embedding_metadata_english_v1.csv`
- `artifacts/embeddings/embedding_manifest_english_v1.json`

The reusable embedding functions are implemented in
`src/gitasage/embedding.py`:

- `extract_english_meanings()`
- `build_english_embedding_dataset()`
- `validate_english_embedding_dataset()`
- `generate_embeddings()`

The generated artifacts are excluded from Git and can be recreated
using the asset-generation script.

## 9. Limitations

- English meanings are mechanically extracted from the source data.
- Extracted meanings are not a polished translation.
- Transliteration is used as a fallback where English meanings
  are unavailable.
- Retrieval quality depends on the source text and embedding model.
- The current evaluation dataset is small and requires expansion.


## 10. Alternative Embedding Model Experiment

An alternative embedding model, `BAAI/bge-base-en-v1.5`, was evaluated.

| Property | MiniLM baseline | BGE experiment |
|---|---:|---:|
| Model | `sentence-transformers/all-MiniLM-L6-v2` | `BAAI/bge-base-en-v1.5` |
| Embedding dimensions | 384 | 768 |
| Maximum sequence length | 256 | 512 |
| Dataset records | 701 | 701 |
| Device used | CPU | CPU |

Both models generated normalized embeddings for the same 701 verse records.

BGE artifacts were saved separately:

- `verse_embeddings_bge_base_v1.npy`
- `embedding_metadata_bge_base_v1.csv`
- `embedding_manifest_bge_base_v1.json`

These artifacts are experimental and do not replace the MiniLM baseline.

The models were compared on the 15-query development benchmark. MiniLM achieved Precision@5 of 0.5200, Recall@5 of 0.5103, and MRR of 0.9000. BGE achieved 0.2133, 0.2190, and 0.3800 respectively.

MiniLM therefore remains the selected model. The benchmark is development data, partly informed by retrieval diagnostics, rather than an independent held-out test set.

Comparison files are stored under `evaluation/model_comparison/`.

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

The embedding pipeline is implemented in:

src/gitasage/embedding.py

The reusable functions include:

- extract_english_meanings()
- build_english_embedding_dataset()
- validate_english_embedding_dataset()
- generate_embeddings()

The model name, embedding dimension, and sequence length are
documented in the project configuration.

## 9. Limitations

- English meanings are mechanically extracted from the source data.
- Extracted meanings are not a polished translation.
- Transliteration is used as a fallback where English meanings
  are unavailable.
- Retrieval quality depends on the source text and embedding model.
- The current evaluation dataset is small and requires expansion.

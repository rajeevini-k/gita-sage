# GitaSage - Semantic Retrieval Pipeline

## 1. Objective

The retrieval pipeline identifies Bhagavad Gita verses that are
semantically relevant to a user's question.

It uses sentence embeddings and cosine similarity to rank verses.

## 2. Retrieval Architecture

The retrieval workflow consists of:

1. Accepting a user query.
2. Generating an embedding for the query.
3. Comparing the query embedding against stored verse embeddings.
4. Calculating cosine similarity scores.
5. Ranking verses by similarity.
6. Returning the top-k relevant verse records.

## 3. Similarity Metric

Cosine similarity is used to measure similarity between vectors.

The embedding vectors are normalized before comparison.

The similarity calculation is:

similarity = query_vector dot verse_vector

Higher scores indicate greater similarity in the embedding space.

Similarity scores are not probabilities and should not be interpreted
as confidence percentages.

## 4. Retrieval Implementation

The retrieval function is implemented in:

src/gitasage/retrieval.py

Main function:

retrieve_verses()

Inputs:

- query
- model
- embeddings
- metadata
- verses_df
- top_k

Output:

A ranked DataFrame containing retrieved verse information and
similarity scores.

The implementation validates:

- Non-empty queries
- Positive top_k values
- Embedding matrix dimensions
- Finite embedding values
- Metadata row counts
- Unique verse IDs and references
- Embedding index alignment
- Source dataset consistency

## 5. Retrieval Evaluation Dataset

The project maintains two evaluation stages:

- Original benchmark: three queries covering anger, duty, and mind.
- Expanded development benchmark: 15 queries covering anger, duty, mind control, attachment, equanimity, devotion, faith, knowledge, selfless action, compassion, fear, sense control, action and inaction, inner peace, and mental steadiness.

The expanded benchmark is stored in:

- `evaluation/expanded_ground_truth_v3.csv`
- `evaluation/expanded_relevance_judgments_v2.csv`

Relevance judgments are project annotations. They are not exhaustive or authoritative interpretations.

Some expanded judgments were added after examining retrieval results. Therefore, the expanded benchmark is development data and should not be treated as an independent held-out test set.

## 6. Evaluation Metrics

The following metrics are used:

### Precision@5

Measures the proportion of the five retrieved verses that are
relevant to the query.

### Recall@5

Measures the proportion of the judged relevant verses that appear
in the top five retrieved results.

### Mean Reciprocal Rank (MRR)

Measures the reciprocal rank of the first relevant retrieved verse.

## 7. Representation Comparison

Two representations were compared:

- Original retrieval text
- English-focused meanings representation

Initial average evaluation results:

| Metric | Original | English-focused |
|---|---:|---:|
| Precision@5 | 0.60 | 0.80 |
| Recall@5 | 0.4286 | 0.5714 |
| MRR | 0.75 | 1.00 |

The English-focused representation performed better on the three
initial evaluation queries.

These results are preliminary and should not be treated as
generalizable performance guarantees.

## 8. Current Baseline

The current retrieval baseline uses:

- Embedding model: sentence-transformers/all-MiniLM-L6-v2
- Embedding dimension: 384
- Similarity metric: Cosine similarity
- Top-k: 5
- Text representation: English-focused meanings with transliteration
  fallback

## 9. Automated Testing

Retrieval tests are available in:

tests/test_retrieval.py

The tests cover:

- Valid retrieval
- Top-k behavior
- Empty query validation
- Invalid top-k validation
- Embedding dimension mismatch
- Invalid embedding values
- Duplicate metadata validation
- Embedding index alignment
- Missing source records

## 10. Limitations and Future Improvements

The expanded development evaluation contains 15 queries. Further improvements should include:

- Creating an independent held-out evaluation set.
- Reviewing relevance judgments independently of model outputs.
- Investigating weak retrieval topics, especially devotion and fear.
- Evaluating query formulation and retrieval alternatives.
- Testing retrieval quality across additional question types.

The retrieval pipeline is integrated with the evidence-based answer synthesis and Python CLI. Retrieval quality and answer quality remain separate evaluation concerns.


## 11. Embedding Model Comparison

The project compared the existing MiniLM baseline with `BAAI/bge-base-en-v1.5` using the same 15-query development benchmark and top-k value of 5.

| Metric | MiniLM | BGE |
|---|---:|---:|
| Precision@5 | 0.5200 | 0.2133 |
| Recall@5 | 0.5103 | 0.2190 |
| MRR | 0.9000 | 0.3800 |

MiniLM performed better on all three aggregate metrics and remains the selected retrieval model.

BGE was evaluated experimentally and was not adopted as the default model.

Experiment outputs are stored in `evaluation/model_comparison/`.

The comparison is based on a development benchmark partly informed by retrieval diagnostics. It does not establish independent test-set performance.

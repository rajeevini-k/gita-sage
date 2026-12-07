# GitaSage Experimental Evaluation

## 1. KMeans Verse Clustering

The 701 verse embeddings (384 dimensions) were clustered using KMeans.

- Algorithm: KMeans
- Random state: 42
- Initializations: 20
- Tested cluster counts: K = 2 through 10
- Evaluation: cosine silhouette score

Best result:

| Metric | Result |
|---|---:|
| Best K | 2 |
| Cosine silhouette score | 0.114526 |
| Cluster 0 | 216 verses |
| Cluster 1 | 485 verses |

Interpretation: The relatively low silhouette score indicates weak cluster separation. The experiment demonstrates clustering feasibility, not clearly separated semantic categories.

Results: `evaluation/clustering/`

## 2. Retrieval Error Analysis

The 15-query development benchmark was analysed against its ground-truth relevance references.

- Queries analysed: 15
- Queries with at least one missed relevant verse: 15
- Total missed relevant verses: 38

The top-five retrieval limit means some relevant verses remain outside the returned results.

Results: `evaluation/error_analysis/retrieval_errors.csv`

## 3. Similarity Metric Ablation

The same normalized MiniLM embeddings and 15-query benchmark were evaluated using cosine similarity and Euclidean distance.

| Metric | Cosine | Euclidean |
|---|---:|---:|
| Precision@5 | 0.5200 | 0.5200 |
| Recall@5 | 0.510317 | 0.510317 |
| MRR | 0.9000 | 0.9000 |

Conclusion: Both metrics produce identical rankings for L2-normalized vectors. Cosine similarity remains the baseline.

Results: `evaluation/ablation/`

## 4. PyTorch Neural Retrieval Experiment

A trainable query projection network was tested against the unchanged MiniLM baseline.

Architecture:
- Input dimension: 384
- Hidden dimension: 256
- Output dimension: 384
- Activation: ReLU
- Dropout: 0.1
- Optimizer: AdamW
- Learning rate: 0.0005
- Training epochs: 200
- Training queries: 10
- Held-out queries: 5
- Training device: CPU

Held-out results:

| Metric | MiniLM baseline | PyTorch projection |
|---|---:|---:|
| Precision@5 | 0.44 | 0.16 |
| Recall@5 | 0.466667 | 0.211905 |
| MRR | 0.800000 | 0.466667 |

Conclusion: The projection network did not outperform the baseline. MiniLM is retained as the retrieval model.

Evaluation limitation: The five held-out queries are a split of the existing 15-query development benchmark, not an independent external test set. The result is preliminary.

Checkpoint and results: `evaluation/pytorch_experiment/`

## 5. MLflow Experiment Tracking

MLflow 3.18.0 was configured with a SQLite tracking backend.

Tracking experiment: `GitaSage_Experiments`

Five completed runs:
1. KMeans clustering
2. Cosine ablation
3. Euclidean ablation
4. MiniLM baseline
5. PyTorch projection

Tracked information includes experiment parameters, metrics and result artifacts.

Local tracking database: `mlflow.db`

Start the MLflow UI from the project root:

```bash
mlflow ui --backend-store-uri sqlite:///mlflow.db
```

The SQLite database is local and is excluded from Git.

## 6. Docker Containerization

Docker configuration files are included:

- `Dockerfile`
- `.dockerignore`
- `scripts/docker-entrypoint.sh`

The container is configured to install CPU-based PyTorch, install project dependencies, build missing assets and launch the GitaSage CLI.

Docker build and runtime validation remain pending because Docker is not available in the current Google Colab environment.

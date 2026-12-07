
import numpy as np
import pandas as pd


def retrieve_verses(
    query,
    model,
    embeddings,
    metadata,
    verses_df,
    top_k=5
):
    """Retrieve relevant verses using cosine similarity."""

    if not isinstance(query, str) or not query.strip():
        raise ValueError("Query must be a non-empty string.")

    if not isinstance(top_k, int) or isinstance(top_k, bool) or top_k <= 0:
        raise ValueError("top_k must be a positive integer.")

    if not isinstance(embeddings, np.ndarray) or embeddings.ndim != 2:
        raise ValueError("Embeddings must be a 2D NumPy array.")

    if not np.isfinite(embeddings).all():
        raise ValueError("Embeddings contain invalid values.")

    if len(embeddings) != len(metadata):
        raise ValueError("Embedding and metadata row counts differ.")

    required_metadata = [
        "embedding_index",
        "verse_id",
        "verse_reference"
    ]

    missing = [
        col for col in required_metadata
        if col not in metadata.columns
    ]

    if missing:
        raise ValueError(f"Missing metadata columns: {missing}")

    if metadata["verse_id"].duplicated().any():
        raise ValueError("Metadata contains duplicate verse IDs.")

    if metadata["verse_reference"].duplicated().any():
        raise ValueError("Metadata contains duplicate verse references.")

    expected_indices = np.arange(len(metadata))

    if not np.array_equal(
        metadata["embedding_index"].to_numpy(),
        expected_indices
    ):
        raise ValueError(
            "Metadata embedding_index must match matrix row order."
        )

    if "verse_id" not in verses_df.columns:
        raise ValueError("verses_df must contain verse_id.")

    if "retrieval_text" not in verses_df.columns:
        raise ValueError("verses_df must contain retrieval_text.")

    if verses_df["verse_id"].duplicated().any():
        raise ValueError("Source dataset contains duplicate verse IDs.")

    query_embedding = model.encode(
        [query],
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    if query_embedding.ndim != 2 or query_embedding.shape[0] != 1:
        raise ValueError("Query embedding has an invalid shape.")

    if query_embedding.shape[1] != embeddings.shape[1]:
        raise ValueError("Embedding dimensions do not match.")

    if not np.isfinite(query_embedding).all():
        raise ValueError("Query embedding contains invalid values.")

    similarities = np.dot(embeddings, query_embedding[0])

    ranked_indices = np.argsort(similarities)[::-1][:top_k]

    ranked_metadata = metadata.iloc[ranked_indices][
        ["embedding_index", "verse_id", "verse_reference"]
    ].copy()

    ranked_metadata["similarity_score"] = similarities[ranked_indices]

    # Keep verse_reference from metadata as the canonical reference.
    content_columns = [
        col for col in verses_df.columns
        if col not in ["verse_id", "verse_reference"]
    ]

    results = ranked_metadata.merge(
        verses_df[["verse_id"] + content_columns],
        on="verse_id",
        how="left",
        validate="one_to_one"
    )

    if results["retrieval_text"].isna().any():
        raise ValueError("Some retrieved verses lack source text.")

    if len(results) != len(ranked_indices):
        raise ValueError("Some retrieved verse records could not be matched.")

    results.insert(0, "rank", range(1, len(results) + 1))

    return results.reset_index(drop=True)

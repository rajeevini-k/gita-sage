
import numpy as np
import pandas as pd
import pytest

from gitasage.retrieval import retrieve_verses


class FakeModel:
    """Deterministic model for retrieval unit tests."""

    def encode(
        self,
        texts,
        convert_to_numpy=True,
        normalize_embeddings=True
    ):
        return np.array([[1.0, 0.0]], dtype=np.float32)


@pytest.fixture
def retrieval_data():
    embeddings = np.array(
        [
            [1.0, 0.0],
            [0.8, 0.6],
            [0.0, 1.0],
        ],
        dtype=np.float32
    )

    metadata = pd.DataFrame({
        "embedding_index": [0, 1, 2],
        "verse_id": [101, 102, 103],
        "verse_reference": ["1.1", "1.2", "1.3"],
    })

    verses_df = pd.DataFrame({
        "verse_id": [101, 102, 103],
        "verse_reference": ["1.1", "1.2", "1.3"],
        "retrieval_text": [
            "First test verse",
            "Second test verse",
            "Third test verse",
        ],
    })

    return FakeModel(), embeddings, metadata, verses_df


def test_retrieval_returns_correct_similarity_ranking(retrieval_data):
    model, embeddings, metadata, verses_df = retrieval_data

    result = retrieve_verses(
        "test query",
        model,
        embeddings,
        metadata,
        verses_df,
        top_k=3
    )

    assert result["verse_reference"].tolist() == [
        "1.1", "1.2", "1.3"
    ]

    assert result["rank"].tolist() == [1, 2, 3]

    assert np.allclose(
        result["similarity_score"].to_numpy(),
        [1.0, 0.8, 0.0],
        atol=1e-6
    )


def test_top_k_limits_results(retrieval_data):
    model, embeddings, metadata, verses_df = retrieval_data

    result = retrieve_verses(
        "test query",
        model,
        embeddings,
        metadata,
        verses_df,
        top_k=2
    )

    assert len(result) == 2
    assert result["verse_reference"].tolist() == ["1.1", "1.2"]


def test_retrieval_returns_single_canonical_reference(retrieval_data):
    model, embeddings, metadata, verses_df = retrieval_data

    result = retrieve_verses(
        "test query",
        model,
        embeddings,
        metadata,
        verses_df
    )

    assert "verse_reference" in result.columns
    assert "verse_reference_x" not in result.columns
    assert "verse_reference_y" not in result.columns


def test_empty_query_is_rejected(retrieval_data):
    model, embeddings, metadata, verses_df = retrieval_data

    with pytest.raises(ValueError, match="non-empty"):
        retrieve_verses(
            "   ", model, embeddings, metadata, verses_df
        )


def test_invalid_top_k_is_rejected(retrieval_data):
    model, embeddings, metadata, verses_df = retrieval_data

    with pytest.raises(ValueError):
        retrieve_verses(
            "test query",
            model,
            embeddings,
            metadata,
            verses_df,
            top_k=0
        )


def test_embedding_metadata_row_mismatch_is_rejected(retrieval_data):
    model, embeddings, metadata, verses_df = retrieval_data

    with pytest.raises(ValueError, match="row counts"):
        retrieve_verses(
            "test query",
            model,
            embeddings[:2],
            metadata,
            verses_df
        )


def test_duplicate_metadata_references_are_rejected(retrieval_data):
    model, embeddings, metadata, verses_df = retrieval_data

    metadata.loc[1, "verse_reference"] = "1.1"

    with pytest.raises(ValueError, match="duplicate verse references"):
        retrieve_verses(
            "test query",
            model,
            embeddings,
            metadata,
            verses_df
        )


def test_incorrect_embedding_index_is_rejected(retrieval_data):
    model, embeddings, metadata, verses_df = retrieval_data

    metadata.loc[1, "embedding_index"] = 5

    with pytest.raises(ValueError, match="row order"):
        retrieve_verses(
            "test query",
            model,
            embeddings,
            metadata,
            verses_df
        )


def test_missing_source_verse_is_rejected(retrieval_data):
    model, embeddings, metadata, verses_df = retrieval_data

    verses_df = verses_df[verses_df["verse_id"] != 101]

    with pytest.raises(ValueError, match="lack source text"):
        retrieve_verses(
            "test query",
            model,
            embeddings,
            metadata,
            verses_df,
            top_k=1
        )

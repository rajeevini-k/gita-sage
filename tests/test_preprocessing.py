
"""Unit tests for the GitaSage preprocessing module."""

import pandas as pd
import pytest

from src.gitasage.preprocessing import (
    build_processed_dataset,
    validate_processed_dataset,
)


@pytest.fixture
def sample_verses():
    """Create a small sample of raw verse records."""

    return pd.DataFrame([
        {
            "id": 1,
            "chapter_id": 1,
            "chapter_number": 1,
            "verse_number": 1,
            "text": " संस्कृत श्लोक 1 ",
            "transliteration": " verse one ",
            "word_meanings": "Meaning one",
        },
        {
            "id": 2,
            "chapter_id": 1,
            "chapter_number": 1,
            "verse_number": 2,
            "text": " संस्कृत श्लोक 2 ",
            "transliteration": " verse two ",
            "word_meanings": "Meaning two",
        },
    ])


@pytest.fixture
def sample_chapters():
    """Create sample chapter metadata."""

    return pd.DataFrame([
        {
            "chapter_number": 1,
            "name_translation": "Arjuna Visada Yoga",
            "chapter_summary": "Introduction to the Bhagavad Gita.",
        }
    ])


def test_processed_dataset_shape(sample_verses, sample_chapters):
    """Check the number of records and columns."""

    result = build_processed_dataset(
        sample_verses,
        sample_chapters,
    )

    assert result.shape == (2, 11)


def test_verse_references_are_strings(sample_verses, sample_chapters):
    """Check that verse references retain string representation."""

    result = build_processed_dataset(
        sample_verses,
        sample_chapters,
    )

    assert result["verse_reference"].tolist() == ["1.1", "1.2"]
    assert result["verse_reference"].is_unique


def test_text_whitespace_is_cleaned(sample_verses, sample_chapters):
    """Check that only outer whitespace is removed."""

    result = build_processed_dataset(
        sample_verses,
        sample_chapters,
    )

    assert result.iloc[0]["sanskrit_text"] == "संस्कृत श्लोक 1"
    assert result.iloc[0]["transliteration"] == "verse one"


def test_retrieval_text_is_created(sample_verses, sample_chapters):
    """Check that retrieval text contains essential verse information."""

    result = build_processed_dataset(
        sample_verses,
        sample_chapters,
    )

    retrieval_text = result.iloc[0]["retrieval_text"]

    assert "Bhagavad Gita 1.1" in retrieval_text
    assert "Arjuna Visada Yoga" in retrieval_text
    assert "संस्कृत श्लोक 1" in retrieval_text
    assert "verse one" in retrieval_text


def test_dataset_validation_passes(sample_verses, sample_chapters):
    """Check that a valid processed dataset passes validation."""

    result = build_processed_dataset(
        sample_verses,
        sample_chapters,
    )

    assert validate_processed_dataset(
        result,
        expected_count=2,
        expected_chapters=1,
    ) is True


def test_duplicate_verse_ids_are_rejected(sample_verses, sample_chapters):
    """Check that duplicate verse IDs are detected."""

    result = build_processed_dataset(
        sample_verses,
        sample_chapters,
    )

    result.loc[1, "verse_id"] = result.loc[0, "verse_id"]

    with pytest.raises(ValueError, match="Duplicate verse IDs"):
        validate_processed_dataset(result, expected_count=2)


def test_duplicate_verse_references_are_rejected(
    sample_verses,
    sample_chapters,
):
    """Check that duplicate verse references are detected."""

    result = build_processed_dataset(
        sample_verses,
        sample_chapters,
    )

    result.loc[1, "verse_reference"] = "1.1"

    with pytest.raises(ValueError, match="Duplicate verse references"):
        validate_processed_dataset(result, expected_count=2)


def test_unmatched_chapter_metadata_is_rejected(
    sample_verses,
    sample_chapters,
):
    """Check that missing chapter metadata causes an error."""

    invalid_verses = sample_verses.copy()
    invalid_verses.loc[0, "chapter_number"] = 99

    with pytest.raises(ValueError, match="no matching chapter metadata"):
        build_processed_dataset(invalid_verses, sample_chapters)


def test_missing_required_column_is_rejected(
    sample_verses,
    sample_chapters,
):
    """Check that missing source columns cause an error."""

    invalid_verses = sample_verses.drop(columns=["transliteration"])

    with pytest.raises(ValueError, match="Missing verse columns"):
        build_processed_dataset(invalid_verses, sample_chapters)

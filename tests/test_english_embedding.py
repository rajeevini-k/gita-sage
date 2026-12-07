
import pandas as pd
import pytest

from gitasage.embedding import (
    extract_english_meanings,
    build_english_embedding_dataset,
    validate_english_embedding_dataset,
)


class DummyTokenizer:
    """Minimal callable tokenizer compatible with the production validator."""

    def __call__(
        self,
        text,
        add_special_tokens=True,
        truncation=False,
    ):
        tokens = str(text).split()

        if add_special_tokens:
            tokens = ["START"] + tokens + ["END"]

        return {"input_ids": list(range(len(tokens)))}


def sample_verses():
    return pd.DataFrame({
        "verse_id": [1, 2, 3],
        "verse_reference": ["1.1", "1.2", "11.19"],
        "word_meanings": [
            "dharma—duty; karma—action",
            "manaḥ—mind; śānti—peace",
            "anādi-madhyāntam ananta-vīryam",
        ],
        "transliteration": [
            "verse one transliteration",
            "verse two transliteration",
            "anādi-madhyāntam ananta-vīryam",
        ],
    })


def test_extract_english_meanings():
    assert extract_english_meanings(
        "dharma—duty; karma—action"
    ) == "duty action"


def test_extraction_handles_missing_english_gloss():
    assert extract_english_meanings(
        "anādi-madhyāntam ananta-vīryam"
    ) == ""


def test_english_meanings_are_used():
    result = build_english_embedding_dataset(sample_verses())
    row = result[result["verse_reference"] == "1.1"].iloc[0]

    assert row["embedding_text"] == "duty action"
    assert row["embedding_text_source"] == "english_meanings"


def test_transliteration_fallback_is_used():
    result = build_english_embedding_dataset(sample_verses())
    row = result[result["verse_reference"] == "11.19"].iloc[0]

    assert row["embedding_text"] == "anādi-madhyāntam ananta-vīryam"
    assert row["embedding_text_source"] == "transliteration_fallback"


def test_original_rows_and_columns_are_preserved():
    source = sample_verses()
    result = build_english_embedding_dataset(source)

    assert len(result) == len(source)

    for column in source.columns:
        assert column in result.columns


def test_no_embedding_text_is_empty():
    result = build_english_embedding_dataset(sample_verses())

    assert result["embedding_text"].notna().all()
    assert result["embedding_text"].str.strip().ne("").all()


def test_embedding_dataset_passes_validation():
    result = build_english_embedding_dataset(sample_verses())

    token_counts = validate_english_embedding_dataset(
        result, DummyTokenizer(), max_length=256
    )

    assert len(token_counts) == len(result)
    assert token_counts.max() <= 256


def test_duplicate_verse_references_are_rejected():
    source = sample_verses()
    source.loc[1, "verse_reference"] = "1.1"
    result = build_english_embedding_dataset(source)

    with pytest.raises(ValueError):
        validate_english_embedding_dataset(
            result, DummyTokenizer(), max_length=256
        )


def test_overlength_embedding_text_is_rejected():
    source = sample_verses()
    source.loc[0, "word_meanings"] = (
        "meaning—" + " ".join(["word"] * 300)
    )
    result = build_english_embedding_dataset(source)

    with pytest.raises(ValueError):
        validate_english_embedding_dataset(
            result, DummyTokenizer(), max_length=20
        )

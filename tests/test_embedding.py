
import pandas as pd
import pytest

from gitasage.embedding import (
    create_embedding_text,
    build_embedding_dataset,
    validate_embedding_dataset
)


class DummyTokenizer:
    """Simple tokenizer for deterministic unit tests."""

    def __call__(
        self,
        text,
        add_special_tokens=False,
        truncation=False
    ):
        tokens = str(text).split()

        if add_special_tokens:
            tokens = ["[CLS]"] + tokens + ["[SEP]"]

        return {"input_ids": list(range(len(tokens)))}

    def decode(
        self,
        token_ids,
        skip_special_tokens=True,
        clean_up_tokenization_spaces=False
    ):
        return " ".join(["word"] * len(token_ids))

    def num_special_tokens_to_add(self, pair=False):
        return 2


@pytest.fixture
def sample_data():
    return pd.DataFrame({
        "chapter_name": ["Chapter One", "Chapter One"],
        "verse_reference": ["1.1", "1.2"],
        "transliteration": ["verse one", "verse two"],
        "word_meanings": [
            "meaning one two three",
            "meaning four five six"
        ],
        "retrieval_text": [
            "original full text one",
            "original full text two"
        ]
    })


def test_embedding_dataset_preserves_rows(sample_data):
    tokenizer = DummyTokenizer()

    result = build_embedding_dataset(
        sample_data,
        tokenizer,
        max_length=30
    )

    assert len(result) == 2
    assert result["verse_reference"].tolist() == ["1.1", "1.2"]


def test_original_columns_are_preserved(sample_data):
    tokenizer = DummyTokenizer()

    result = build_embedding_dataset(
        sample_data,
        tokenizer,
        max_length=30
    )

    for column in sample_data.columns:
        assert result[column].tolist() == sample_data[column].tolist()


def test_embedding_text_stays_within_limit(sample_data):
    tokenizer = DummyTokenizer()

    result = build_embedding_dataset(
        sample_data,
        tokenizer,
        max_length=30
    )

    assert (result["embedding_token_count"] <= 30).all()


def test_long_word_meanings_are_truncated(sample_data):
    tokenizer = DummyTokenizer()

    sample_data.loc[0, "word_meanings"] = " ".join(
        ["meaning"] * 100
    )

    result = build_embedding_dataset(
        sample_data,
        tokenizer,
        max_length=20
    )

    assert result.loc[0, "word_meanings_truncated"]


def test_short_word_meanings_are_not_truncated(sample_data):
    tokenizer = DummyTokenizer()

    result = build_embedding_dataset(
        sample_data,
        tokenizer,
        max_length=30
    )

    assert not result["word_meanings_truncated"].any()


def test_missing_required_column_is_rejected(sample_data):
    tokenizer = DummyTokenizer()

    sample_data = sample_data.drop(columns=["transliteration"])

    with pytest.raises(ValueError):
        build_embedding_dataset(sample_data, tokenizer)


def test_duplicate_references_are_rejected(sample_data):
    tokenizer = DummyTokenizer()

    result = build_embedding_dataset(
        sample_data,
        tokenizer,
        max_length=30
    )

    result.loc[1, "verse_reference"] = "1.1"

    with pytest.raises(ValueError):
        validate_embedding_dataset(result, max_length=30)


def test_overlength_embedding_is_rejected(sample_data):
    tokenizer = DummyTokenizer()

    result = build_embedding_dataset(
        sample_data,
        tokenizer,
        max_length=30
    )

    result.loc[0, "embedding_token_count"] = 31

    with pytest.raises(ValueError):
        validate_embedding_dataset(result, max_length=30)

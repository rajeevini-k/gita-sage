
import pandas as pd


def create_embedding_text(row, tokenizer, max_length=256):
    """
    Create a length-controlled text representation for embedding.
    Original source columns are never modified.
    """

    prefix = (
        f"Chapter: {row['chapter_name']}. "
        f"Verse: {row['verse_reference']}. "
        f"Transliteration: {row['transliteration']}. "
        "Word meanings: "
    )

    prefix_tokens = tokenizer(
        prefix,
        add_special_tokens=False
    )["input_ids"]

    special_tokens = tokenizer.num_special_tokens_to_add(pair=False)

    available_tokens = (
        max_length - len(prefix_tokens) - special_tokens
    )

    if available_tokens < 0:
        raise ValueError(
            f"Prefix exceeds the token budget for verse "
            f"{row['verse_reference']}."
        )

    original_meanings = str(row["word_meanings"])

    meaning_tokens = tokenizer(
        original_meanings,
        add_special_tokens=False
    )["input_ids"]

    retained_tokens = meaning_tokens[:available_tokens]

    shortened_meanings = tokenizer.decode(
        retained_tokens,
        skip_special_tokens=True,
        clean_up_tokenization_spaces=False
    )

    embedding_text = prefix + shortened_meanings

    actual_token_count = len(
        tokenizer(
            embedding_text,
            add_special_tokens=True,
            truncation=False
        )["input_ids"]
    )

    if actual_token_count > max_length:
        raise ValueError(
            f"Embedding text for verse {row['verse_reference']} "
            f"exceeds the token limit."
        )

    metadata = {
        "embedding_text": embedding_text,
        "embedding_token_count": actual_token_count,
        "word_meanings_original_tokens": len(meaning_tokens),
        "word_meanings_retained_tokens": len(retained_tokens),
        "word_meanings_truncated": (
            len(meaning_tokens) > len(retained_tokens)
        )
    }

    return metadata


def build_embedding_dataset(df, tokenizer, max_length=256):
    """Build embedding inputs and truncation audit metadata."""

    required_columns = [
        "chapter_name",
        "verse_reference",
        "transliteration",
        "word_meanings"
    ]

    missing = [
        column for column in required_columns
        if column not in df.columns
    ]

    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    result = df.copy()

    metadata = result.apply(
        lambda row: create_embedding_text(
            row,
            tokenizer,
            max_length
        ),
        axis=1
    )

    metadata_df = pd.DataFrame(
        metadata.tolist(),
        index=result.index
    )

    for column in metadata_df.columns:
        result[column] = metadata_df[column]

    return result


def validate_embedding_dataset(df, max_length=256):
    """Validate embedding inputs and their audit metadata."""

    required_columns = [
        "embedding_text",
        "embedding_token_count",
        "word_meanings_truncated"
    ]

    missing = [
        column for column in required_columns
        if column not in df.columns
    ]

    if missing:
        raise ValueError(f"Missing validation columns: {missing}")

    if df["embedding_text"].isna().any():
        raise ValueError("Embedding text contains missing values.")

    if (df["embedding_token_count"] > max_length).any():
        raise ValueError("Some embedding texts exceed the token limit.")

    if df["verse_reference"].duplicated().any():
        raise ValueError("Duplicate verse references detected.")

    return True


def generate_embeddings(
    df,
    model,
    batch_size=32,
    normalize_embeddings=True
):
    """
    Generate dense vector embeddings for the prepared verse dataset.
    Returns a NumPy array with one vector per verse.
    """

    import numpy as np

    if "embedding_text" not in df.columns:
        raise ValueError("Missing embedding_text column.")

    if df["embedding_text"].isna().any():
        raise ValueError("Embedding text contains missing values.")

    texts = df["embedding_text"].astype(str).tolist()

    embeddings = model.encode(
        texts,
        batch_size=batch_size,
        show_progress_bar=True,
        convert_to_numpy=True,
        normalize_embeddings=normalize_embeddings
    )

    expected_dimension = model.get_embedding_dimension()

    if embeddings.shape != (len(df), expected_dimension):
        raise ValueError(
            f"Unexpected embedding shape: {embeddings.shape}"
        )

    if not np.isfinite(embeddings).all():
        raise ValueError("Embeddings contain NaN or infinite values.")

    if normalize_embeddings:
        norms = np.linalg.norm(embeddings, axis=1)

        if not np.allclose(norms, 1.0, atol=1e-5):
            raise ValueError("Embedding vectors are not normalized.")

    return embeddings


def extract_english_meanings(text):
    """Extract English glosses from semicolon-separated word meanings."""

    import re

    meanings = []

    for item in str(text).split(";"):
        item = item.strip()

        parts = re.split(r"[—–]", item, maxsplit=1)

        if len(parts) == 2:
            meaning = parts[1].strip()

            if meaning:
                meanings.append(meaning)

    return " ".join(meanings)


def build_english_embedding_dataset(df):
    """Build English-only embedding inputs without changing source data."""

    required_columns = [
        "verse_id",
        "verse_reference",
        "word_meanings"
    ]

    missing = [
        column for column in required_columns
        if column not in df.columns
    ]

    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    result = df.copy()

    result["english_meanings"] = (
        result["word_meanings"]
        .fillna("")
        .apply(extract_english_meanings)
    )

    result["embedding_text"] = result["english_meanings"]

    if result["embedding_text"].str.strip().eq("").any():
        raise ValueError("Some verses have empty English embedding text.")

    return result


def validate_english_embedding_dataset(
    df,
    tokenizer,
    max_length=256
):
    """Validate English-only embedding inputs."""

    if "embedding_text" not in df.columns:
        raise ValueError("Missing embedding_text column.")

    if df["embedding_text"].isna().any():
        raise ValueError("Embedding text contains missing values.")

    token_counts = df["embedding_text"].apply(
        lambda text: len(
            tokenizer(
                str(text),
                add_special_tokens=True,
                truncation=False
            )["input_ids"]
        )
    )

    if (token_counts > max_length).any():
        raise ValueError("Some English embedding texts exceed the token limit.")

    if df["verse_reference"].duplicated().any():
        raise ValueError("Duplicate verse references detected.")

    return token_counts


def build_english_embedding_dataset(df):
    """
    Build English-focused embedding inputs.

    If English word meanings are unavailable, preserve the verse
    using its original transliteration as a documented fallback.
    """

    required_columns = [
        "verse_id",
        "verse_reference",
        "word_meanings",
        "transliteration"
    ]

    missing = [
        column for column in required_columns
        if column not in df.columns
    ]

    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    result = df.copy()

    result["english_meanings"] = (
        result["word_meanings"]
        .fillna("")
        .apply(extract_english_meanings)
    )

    result["embedding_text_source"] = "english_meanings"

    missing_meanings = (
        result["english_meanings"].str.strip().eq("")
    )

    result.loc[
        missing_meanings,
        "embedding_text_source"
    ] = "transliteration_fallback"

    result["embedding_text"] = result["english_meanings"]

    result.loc[
        missing_meanings,
        "embedding_text"
    ] = result.loc[
        missing_meanings,
        "transliteration"
    ].fillna("")

    if result["embedding_text"].str.strip().eq("").any():
        raise ValueError(
            "Some verses have neither English meanings nor transliteration."
        )

    return result


def validate_english_embedding_dataset(
    df,
    tokenizer,
    max_length=256
):
    """Validate embedding text, source coverage and token limits."""

    required_columns = [
        "embedding_text",
        "embedding_text_source",
        "verse_reference"
    ]

    missing = [
        column for column in required_columns
        if column not in df.columns
    ]

    if missing:
        raise ValueError(f"Missing columns: {missing}")

    if df["embedding_text"].isna().any():
        raise ValueError("Embedding text contains missing values.")

    if df["embedding_text"].str.strip().eq("").any():
        raise ValueError("Embedding text contains empty strings.")

    if df["verse_reference"].duplicated().any():
        raise ValueError("Duplicate verse references detected.")

    token_counts = df["embedding_text"].apply(
        lambda text: len(
            tokenizer(
                str(text),
                add_special_tokens=True,
                truncation=False
            )["input_ids"]
        )
    )

    if (token_counts > max_length).any():
        raise ValueError("Some embedding texts exceed the token limit.")

    return token_counts

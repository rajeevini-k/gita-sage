
"""Data loading, preprocessing, and validation for GitaSage."""

import json
from pathlib import Path

import pandas as pd


EXPECTED_VERSE_COUNT = 701


def load_raw_data(raw_dir):
    """Load the original verse and chapter JSON files."""

    raw_dir = Path(raw_dir)

    with open(raw_dir / "verse.json", encoding="utf-8") as file:
        verses = json.load(file)

    with open(raw_dir / "chapters.json", encoding="utf-8") as file:
        chapters = json.load(file)

    return pd.DataFrame(verses), pd.DataFrame(chapters)


def build_processed_dataset(verses_df, chapters_df):
    """Transform raw source records into a retrieval-ready dataset."""

    verse_columns = [
        "id",
        "chapter_id",
        "chapter_number",
        "verse_number",
        "text",
        "transliteration",
        "word_meanings",
    ]

    chapter_columns = [
        "chapter_number",
        "name_translation",
        "chapter_summary",
    ]

    missing_verse_columns = set(verse_columns) - set(verses_df.columns)
    missing_chapter_columns = set(chapter_columns) - set(chapters_df.columns)

    if missing_verse_columns:
        raise ValueError(
            f"Missing verse columns: {sorted(missing_verse_columns)}"
        )

    if missing_chapter_columns:
        raise ValueError(
            f"Missing chapter columns: {sorted(missing_chapter_columns)}"
        )

    verses = verses_df[verse_columns].copy()
    chapters = chapters_df[chapter_columns].copy()

    if chapters["chapter_number"].duplicated().any():
        raise ValueError("Duplicate chapter numbers found in chapter metadata.")

    merged = verses.merge(
        chapters,
        on="chapter_number",
        how="left",
        validate="many_to_one",
        indicator=True,
    )

    unmatched = merged["_merge"] != "both"

    if unmatched.any():
        raise ValueError(
            f"{int(unmatched.sum())} verses have no matching chapter metadata."
        )

    merged = merged.drop(columns="_merge")

    text_columns = [
        "text",
        "transliteration",
        "word_meanings",
        "name_translation",
        "chapter_summary",
    ]

    for column in text_columns:
        merged[column] = merged[column].astype("string").str.strip()

    processed = pd.DataFrame()

    processed["verse_id"] = merged["id"]
    processed["chapter_id"] = merged["chapter_id"]
    processed["chapter_number"] = merged["chapter_number"]
    processed["verse_number"] = merged["verse_number"]

    # A verse reference is an identifier, so preserve it as a string.
    processed["verse_reference"] = (
        merged["chapter_number"].astype(str)
        + "."
        + merged["verse_number"].astype(str)
    ).astype("string")

    processed["sanskrit_text"] = merged["text"]
    processed["transliteration"] = merged["transliteration"]
    processed["word_meanings"] = merged["word_meanings"]
    processed["chapter_name"] = merged["name_translation"]
    processed["chapter_summary"] = merged["chapter_summary"]

    processed["retrieval_text"] = (
        "Bhagavad Gita "
        + processed["verse_reference"]
        + "\nChapter: "
        + processed["chapter_name"]
        + "\nSanskrit: "
        + processed["sanskrit_text"]
        + "\nTransliteration: "
        + processed["transliteration"]
        + "\nWord meanings: "
        + processed["word_meanings"]
    )

    return processed


def validate_processed_dataset(df, expected_count=EXPECTED_VERSE_COUNT, expected_chapters=18):
    """Validate required fields and dataset integrity."""

    required_columns = [
        "verse_id",
        "chapter_id",
        "chapter_number",
        "verse_number",
        "verse_reference",
        "sanskrit_text",
        "transliteration",
        "word_meanings",
        "chapter_name",
        "chapter_summary",
        "retrieval_text",
    ]

    missing_columns = set(required_columns) - set(df.columns)

    if missing_columns:
        raise ValueError(
            f"Missing processed columns: {sorted(missing_columns)}"
        )

    if len(df) != expected_count:
        raise ValueError(
            f"Expected {expected_count} records, found {len(df)}."
        )

    if df[required_columns].isna().any().any():
        raise ValueError("Missing values found in required columns.")

    if not df["verse_id"].is_unique:
        raise ValueError("Duplicate verse IDs found.")

    if not df["verse_reference"].is_unique:
        raise ValueError("Duplicate verse references found.")

    if not df["sanskrit_text"].str.len().gt(0).all():
        raise ValueError("Empty Sanskrit text found.")

    if not df["retrieval_text"].str.len().gt(0).all():
        raise ValueError("Empty retrieval text found.")

    if df["chapter_number"].nunique() != expected_chapters:
        raise ValueError(
            f"Expected records from {expected_chapters} chapters."
        )

    return True


def preprocess_dataset(raw_dir, output_path):
    """Run the complete preprocessing pipeline and save the CSV."""

    verses_df, chapters_df = load_raw_data(raw_dir)

    processed_df = build_processed_dataset(
        verses_df,
        chapters_df,
    )

    validate_processed_dataset(processed_df)

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    processed_df.to_csv(
        output_path,
        index=False,
        encoding="utf-8",
    )

    # Verify the saved file, preserving verse references as strings.
    reloaded_df = pd.read_csv(
        output_path,
        encoding="utf-8",
        dtype={"verse_reference": "string"},
    )

    validate_processed_dataset(reloaded_df)

    from pandas.testing import assert_frame_equal

    assert_frame_equal(
        processed_df,
        reloaded_df,
        check_dtype=False,
        check_exact=True,
    )

    return processed_df

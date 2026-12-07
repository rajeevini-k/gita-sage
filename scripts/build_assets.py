import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import requests
from sentence_transformers import SentenceTransformer
from transformers import AutoTokenizer

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from gitasage.preprocessing import preprocess_dataset
from gitasage.embedding import (
    build_english_embedding_dataset,
    validate_english_embedding_dataset,
    generate_embeddings,
)

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
EXPECTED_DIMENSION = 384
BATCH_SIZE = 32
MAX_LENGTH = 256

RAW_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_PATH = PROJECT_ROOT / "data" / "processed" / "verses.csv"
ARTIFACT_DIR = PROJECT_ROOT / "artifacts" / "embeddings"

SOURCES = {
    "verse.json": {
        "url": "https://raw.githubusercontent.com/gita/gita/main/data/verse.json",
        "sha256": "063c7d98acc059bab1f6bdea7d0131aa2d5a07cbb92724e33aefc991d1d5d5f5",
    },
    "chapters.json": {
        "url": "https://raw.githubusercontent.com/gita/gita/main/data/chapters.json",
        "sha256": "bf6d0a8ef6b0c3a10f7a8e9df9e80ce489ca9f536c87b02cfb58448071aee0d6",
    },
}


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def download_source_files():
    RAW_DIR.mkdir(parents=True, exist_ok=True)

    for filename, details in SOURCES.items():
        destination = RAW_DIR / filename

        print(f"Checking source file: {filename}")

        if not destination.exists():
            response = requests.get(details["url"], timeout=60)
            response.raise_for_status()
            destination.write_bytes(response.content)

        actual_hash = sha256_file(destination)

        if actual_hash != details["sha256"]:
            raise ValueError(
                f"SHA-256 mismatch for {filename}. "
                "The source snapshot may have changed. "
                f"Expected {details['sha256']}, got {actual_hash}."
            )

        print(f"Verified: {filename}")


def main():
    print("=" * 75)
    print("GITASAGE ASSET GENERATION")
    print("=" * 75)

    download_source_files()

    print("\nStep 1: Preprocessing source dataset")

    verses_df = preprocess_dataset(
        RAW_DIR,
        PROCESSED_PATH,
    )

    if len(verses_df) != 701:
        raise ValueError(
            f"Expected 701 verses, found {len(verses_df)}."
        )

    print("Processed dataset:", verses_df.shape)

    print("\nStep 2: Preparing English-focused embedding text")

    embedding_df = build_english_embedding_dataset(verses_df)

    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)

    token_counts = validate_english_embedding_dataset(
        embedding_df,
        tokenizer,
        max_length=MAX_LENGTH,
    )

    print("Embedding inputs:", len(embedding_df))
    print("Text source counts:")
    print(embedding_df["embedding_text_source"].value_counts())
    print("Maximum token count:", int(token_counts.max()))

    print("\nStep 3: Loading embedding model on CPU")

    model = SentenceTransformer(
        MODEL_NAME,
        device="cpu",
    )

    if model.get_embedding_dimension() != EXPECTED_DIMENSION:
        raise ValueError("Unexpected embedding dimension.")

    print("\nStep 4: Generating normalized embeddings")

    embeddings = generate_embeddings(
        embedding_df,
        model,
        batch_size=BATCH_SIZE,
        normalize_embeddings=True,
    )

    embeddings = embeddings.astype(np.float32)

    if embeddings.shape != (701, EXPECTED_DIMENSION):
        raise ValueError(
            f"Unexpected embedding matrix shape: {embeddings.shape}"
        )

    ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)

    embeddings_path = ARTIFACT_DIR / "verse_embeddings_english_v1.npy"
    metadata_path = ARTIFACT_DIR / "embedding_metadata_english_v1.csv"
    manifest_path = ARTIFACT_DIR / "embedding_manifest_english_v1.json"

    print("\nStep 5: Creating aligned metadata")

    metadata = pd.DataFrame({
        "embedding_index": np.arange(len(embedding_df)),
        "verse_id": embedding_df["verse_id"].to_numpy(),
        "verse_reference": embedding_df["verse_reference"].astype("string"),
        "chapter_number": embedding_df["chapter_number"].to_numpy(),
        "chapter_name": embedding_df["chapter_name"].to_numpy(),
        "embedding_token_count": token_counts.to_numpy(),
        "embedding_text_source": embedding_df["embedding_text_source"].to_numpy(),
    })

    if metadata["verse_id"].duplicated().any():
        raise ValueError("Duplicate verse IDs in metadata.")

    if metadata["verse_reference"].duplicated().any():
        raise ValueError("Duplicate verse references in metadata.")

    np.save(embeddings_path, embeddings)
    metadata.to_csv(metadata_path, index=False, encoding="utf-8")

    embedding_hash = sha256_file(embeddings_path)

    manifest = {
        "artifact_version": "english_v1",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "dataset": {
            "name": "Bhagavad Gita",
            "verse_count": len(verses_df),
            "row_order": "verse_id order from processed dataset",
        },
        "source_files": {
            filename: {
                "url": details["url"],
                "sha256": details["sha256"],
            }
            for filename, details in SOURCES.items()
        },
        "embedding": {
            "model_name": MODEL_NAME,
            "dimension": EXPECTED_DIMENSION,
            "data_type": "float32",
            "similarity_metric": "cosine",
            "normalized": True,
            "batch_size": BATCH_SIZE,
        },
        "preprocessing": {
            "strategy": "English meanings extracted from word_meanings",
            "fallback_strategy": "transliteration when English meanings are unavailable",
            "fallback_verses": metadata.loc[
                metadata["embedding_text_source"] == "transliteration_fallback",
                "verse_reference",
            ].tolist(),
            "maximum_token_length": MAX_LENGTH,
            "maximum_observed_tokens": int(token_counts.max()),
        },
        "evaluation": {
            "ground_truth_query_count": 3,
            "average_precision_at_5": 0.8,
            "average_recall_at_5": 0.571429,
            "mean_reciprocal_rank": 1.0,
            "comparison": "Same top-5 results as previous English-only experiment",
        },
        "files": {
            "embeddings": embeddings_path.name,
            "metadata": metadata_path.name,
        },
        "integrity": {
            "embedding_sha256": embedding_hash,
        },
    }

    manifest_path.write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    print("\nStep 6: Verifying saved artifacts")

    saved_embeddings = np.load(embeddings_path)
    saved_metadata = pd.read_csv(
        metadata_path,
        dtype={"verse_reference": "string"},
    )

    assert saved_embeddings.shape == (701, 384)
    assert len(saved_metadata) == 701
    assert saved_metadata["embedding_index"].tolist() == list(range(701))
    assert np.isfinite(saved_embeddings).all()

    print("Embedding shape:", saved_embeddings.shape)
    print("Metadata shape:", saved_metadata.shape)
    print("Embedding SHA-256:", embedding_hash)
    print("Manifest:", manifest_path)

    print("\nASSET GENERATION COMPLETED SUCCESSFULLY")


if __name__ == "__main__":
    main()

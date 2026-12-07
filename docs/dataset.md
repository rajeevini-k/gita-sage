
# GitaSage Dataset Documentation

## 1. Dataset Overview

GitaSage uses a Sanskrit Bhagavad Gita corpus containing 701 verse
records distributed across 18 chapters.

The selected source repository provides Sanskrit verse text,
transliteration, word meanings and chapter metadata.

The project uses Sanskrit verse text as its primary source content.
Word meanings are retained as supporting metadata and are not treated
as complete English translations.

## 2. Data Source and Provenance

- Source repository: https://github.com/gita/gita
- Verse data: https://github.com/gita/gita/blob/main/data/verse.json
- Chapter data: https://github.com/gita/gita/blob/main/data/chapters.json
- Source license file: https://github.com/gita/gita/blob/main/LICENSE

The repository contains an Unlicense file. This project records that
source-level license information for provenance. The presence of this
file should not be interpreted as a separate legal assessment of every
third-party contribution or translation in the repository.

GitaSage's primary corpus uses the Sanskrit verse records. Translation
records are not included in the initial retrieval corpus.

## 3. Dataset Snapshot

The downloaded source snapshot was validated with the following counts:

| Resource | Records |
|---|---:|
| Sanskrit verses | 701 |
| Chapters | 18 |

### SHA-256 checksums

| File | SHA-256 |
|---|---|
| verse.json | `063c7d98acc059bab1f6bdea7d0131aa2d5a07cbb92724e33aefc991d1d5d5f5` |
| chapters.json | `bf6d0a8ef6b0c3a10f7a8e9df9e80ce489ca9f536c87b02cfb58448071aee0d6` |

These checksums identify the downloaded files in this project snapshot.

## 4. Verse Counting Convention

The selected source contains 701 verse records.

GitaSage preserves the source's chapter and verse numbering rather than
assuming that every edition or numbering convention uses the same count.

The source chapter counts are:

| Chapter | Verses |
|---:|---:|
| 1 | 47 |
| 2 | 72 |
| 3 | 43 |
| 4 | 42 |
| 5 | 29 |
| 6 | 47 |
| 7 | 30 |
| 8 | 28 |
| 9 | 34 |
| 10 | 42 |
| 11 | 55 |
| 12 | 20 |
| 13 | 35 |
| 14 | 27 |
| 15 | 20 |
| 16 | 24 |
| 17 | 28 |
| 18 | 78 |
| **Total** | **701** |

## 5. Processed Dataset Schema

The processed dataset contains 11 columns.

| Column | Description |
|---|---|
| `verse_id` | Original source verse identifier |
| `chapter_id` | Original source chapter identifier |
| `chapter_number` | Chapter number |
| `verse_number` | Verse number within its chapter |
| `verse_reference` | String identifier such as `2.47` |
| `sanskrit_text` | Original Sanskrit verse text |
| `transliteration` | Roman-script transliteration |
| `word_meanings` | Source word-level meanings |
| `chapter_name` | English chapter name |
| `chapter_summary` | English chapter summary |
| `retrieval_text` | Structured text prepared for retrieval |

## 6. Preprocessing Methodology

The preprocessing pipeline is implemented in:

`src/gitasage/preprocessing.py`

The pipeline performs these operations:

1. Loads the original verse and chapter JSON files.
2. Selects the required source fields.
3. Joins verse records with chapter metadata.
4. Checks that each verse has matching chapter metadata.
5. Removes leading and trailing whitespace from text fields.
6. Preserves Sanskrit Unicode characters.
7. Generates a string-based verse reference.
8. Creates a structured retrieval text field.
9. Validates record counts, identifiers and required fields.
10. Saves the processed dataset as UTF-8 CSV.
11. Reloads the CSV and verifies that values are preserved.

The original raw JSON files are not modified.

## 7. Retrieval Text Design

The initial retrieval text includes:

- Bhagavad Gita verse reference
- Chapter name
- Sanskrit verse
- Transliteration
- Word meanings

The chapter summary is retained separately as metadata. It is not repeated in every verse's retrieval text, avoiding unnecessary repetition across records.

Alternative retrieval-text configurations can be compared during retrieval experiments.

## 8. Data Validation Results

The initial validation checks confirmed:

- 701 source verse records.
- 701 unique verse IDs.
- 701 unique verse references.
- 18 represented chapters.
- No duplicate Sanskrit text records.
- No missing required source fields.
- Chapter counts match source chapter metadata.
- Sanskrit text survives CSV serialization and reload.
- Original and reloaded processed values match.

Automated preprocessing tests:

**9 passed, 0 failed.**

## 9. Reproducibility

The complete dataset preparation workflow is available through:

`scripts/build_assets.py`

From the project root, install dependencies and execute:

```bash
pip install -r requirements.txt
python scripts/build_assets.py
```

The script downloads the source JSON files, verifies their SHA-256
checksums against the recorded project snapshot, and runs the
`preprocess_dataset()` pipeline.

The processed dataset is saved to:

`data/processed/verses.csv`

The original source JSON files are retained under `data/raw/`.
Generated data files are excluded from Git.

For preprocessing an already downloaded source snapshot, the reusable
function is `preprocess_dataset(raw_dir, output_path)` in
`src/gitasage/preprocessing.py`.

## 10. Limitations

- The corpus follows the selected source repository's numbering convention.
- Word meanings are not complete English translations.
- Chapter summaries provide broad chapter-level context, not verse-specific commentary.
- The initial retrieval corpus is primarily Sanskrit and transliteration.
- Retrieval quality for English-language questions must be evaluated separately.
- Dataset provenance and licensing should be reviewed before adding additional translations or commentary from other sources.

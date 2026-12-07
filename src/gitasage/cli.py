"""Interactive command-line interface for GitaSage."""

from pathlib import Path
import numpy as np
import pandas as pd
from sentence_transformers import SentenceTransformer
from gitasage.qa import answer_question

PROJECT_ROOT = Path(__file__).resolve().parents[2]
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

def load_qa_resources():
    """Load the embedding model and project datasets."""
    data_path = PROJECT_ROOT / "data/processed/verses.csv"
    embeddings_path = PROJECT_ROOT / "artifacts/embeddings/verse_embeddings_english_v1.npy"
    metadata_path = PROJECT_ROOT / "artifacts/embeddings/embedding_metadata_english_v1.csv"

    required_files = [data_path, embeddings_path, metadata_path]
    missing = [str(path) for path in required_files if not path.exists()]
    if missing:
        raise FileNotFoundError("Missing required project files: " + ", ".join(missing))

    print("Loading GitaSage resources...")
    embedding_model = SentenceTransformer(MODEL_NAME, device="cpu")
    verses_df = pd.read_csv(data_path, dtype={"verse_reference": "string"})
    embeddings = np.load(embeddings_path)
    metadata = pd.read_csv(metadata_path, dtype={"verse_reference": "string"})

    if len(verses_df) != len(embeddings) or len(metadata) != len(embeddings):
        raise ValueError("Verse, metadata, and embedding row counts do not match.")
    if embeddings.ndim != 2 or embeddings.shape[1] != 384:
        raise ValueError("Expected a two-dimensional embedding matrix with 384 columns.")

    print("Resources loaded successfully.")
    print(f"Verses available: {len(verses_df)}")
    return embedding_model, embeddings, metadata, verses_df

def display_answer(result):
    """Display the answer and its supporting verse references."""
    print("\nGITASAGE ANSWER")
    print("-" * 65)
    print(result["answer"])
    print("\nSUPPORTING VERSES")
    references = result.get("supporting_verses", [])
    if references:
        print(", ".join(str(ref) for ref in references))
    else:
        print("No supporting verses found.")
    print("\nGROUNDING STATUS:", result.get("grounding_status", "unknown"))
    if result.get("unmapped_references"):
        print("Unmapped retrieved verses:", ", ".join(result["unmapped_references"]))
    print("-" * 65)

def main():
    """Run the interactive question-and-answer loop."""
    try:
        resources = load_qa_resources()
    except Exception as error:
        print(f"Unable to start GitaSage: {error}")
        return

    embedding_model, embeddings, metadata, verses_df = resources
    print("\nGitaSage is ready.")
    print("Ask a question about the Bhagavad Gita.")
    print("Type exit or quit to stop.\n")

    while True:
        try:
            question = input("Your question: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting GitaSage.")
            break

        if question.lower() in {"exit", "quit"}:
            print("Thank you for using GitaSage.")
            break
        if not question:
            print("Please enter a question.\n")
            continue

        try:
            result = answer_question(
                question=question,
                embedding_model=embedding_model,
                embeddings=embeddings,
                metadata=metadata,
                verses_df=verses_df,
                top_k=5
            )
            display_answer(result)
        except Exception as error:
            print(f"Unable to answer this question: {error}")

if __name__ == "__main__":
    main()

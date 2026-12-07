def answer_question(
    question,
    embedding_model,
    embeddings,
    metadata,
    verses_df,
    top_k=5
):
    """Answer a Bhagavad Gita question using retrieval and evidence synthesis."""

    from gitasage.retrieval import retrieve_verses
    from gitasage.generation import build_evidence_based_answer

    if not isinstance(question, str) or not question.strip():
        raise ValueError("Question must be a non-empty string.")

    retrieved_context = retrieve_verses(
        query=question,
        model=embedding_model,
        embeddings=embeddings,
        metadata=metadata,
        verses_df=verses_df,
        top_k=top_k
    )

    result = build_evidence_based_answer(
        question=question,
        retrieved_context=retrieved_context
    )

    result["retrieved_context"] = retrieved_context
    result["retrieval_method"] = "cosine_similarity"
    result["top_k"] = top_k

    return result

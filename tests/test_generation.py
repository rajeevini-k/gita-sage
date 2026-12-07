import pandas as pd
import pytest

from gitasage.generation import build_evidence_based_answer


def make_context(references):
    return pd.DataFrame({
        'verse_reference': references
    })


def test_evidence_answer_contains_supported_statements():
    context = make_context(['2.64', '6.26'])
    result = build_evidence_based_answer('How can I control my mind?', context)
    assert 'attachment and aversion' in result['answer']
    assert 'restless mind wanders' in result['answer']
    assert result['grounding_status'] == 'evidence_based'


def test_supporting_verse_references_are_preserved():
    context = make_context(['2.64', '6.12', '6.26'])
    result = build_evidence_based_answer('How can I control my mind?', context)
    assert result['supporting_verses'] == ['2.64', '6.12', '6.26']


def test_unknown_references_return_insufficient_evidence():
    context = make_context(['99.99'])
    result = build_evidence_based_answer('What does this verse teach?', context)
    assert result['grounding_status'] == 'insufficient_evidence'
    assert result['supporting_verses'] == []


def test_empty_question_is_rejected():
    context = make_context(['6.26'])
    with pytest.raises(ValueError):
        build_evidence_based_answer('', context)


def test_empty_context_is_rejected():
    context = make_context([])
    with pytest.raises(ValueError):
        build_evidence_based_answer('How can I control my mind?', context)


def test_missing_reference_column_is_rejected():
    context = pd.DataFrame({'chapter_name': ['Dhyana Yoga']})
    with pytest.raises(ValueError):
        build_evidence_based_answer('How can I control my mind?', context)


def test_non_dataframe_context_is_rejected():
    with pytest.raises(TypeError):
        build_evidence_based_answer('How can I control my mind?', [])

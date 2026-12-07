from unittest.mock import patch
from gitasage import cli

def test_display_answer_prints_answer_and_references(capsys):
    result = {
        "answer": "The Gita teaches performing duty without attachment.",
        "supporting_verses": ["3.19", "18.9"],
        "grounding_status": "evidence_based",
        "unmapped_references": []
    }
    cli.display_answer(result)
    output = capsys.readouterr().out
    assert "performing duty without attachment" in output
    assert "3.19, 18.9" in output
    assert "evidence_based" in output

def test_main_processes_question_and_exits(capsys):
    fake_resources = (object(), object(), object(), object())
    fake_result = {
        "answer": "Perform your duty without attachment.",
        "supporting_verses": ["3.19"],
        "grounding_status": "evidence_based",
        "unmapped_references": []
    }
    with patch.object(cli, "load_qa_resources", return_value=fake_resources), \
         patch.object(cli, "answer_question", return_value=fake_result) as mock_answer, \
         patch("builtins.input", side_effect=["How should I perform my duty?", "exit"]):
        cli.main()
    mock_answer.assert_called_once()
    assert mock_answer.call_args.kwargs["question"] == "How should I perform my duty?"
    output = capsys.readouterr().out
    assert "GitaSage is ready." in output
    assert "Thank you for using GitaSage." in output

def test_main_handles_resource_loading_error(capsys):
    with patch.object(cli, "load_qa_resources", side_effect=FileNotFoundError("Missing dataset")):
        cli.main()
    output = capsys.readouterr().out
    assert "Unable to start GitaSage" in output
    assert "Missing dataset" in output

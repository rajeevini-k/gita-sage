# GitaSage - Answer Synthesis

## 1. Overview

GitaSage constructs answers from retrieved Bhagavad Gita verses using a manually curated evidence map. The current default implementation prioritizes traceability and controlled evidence over unrestricted language-model generation.

## 2. Processing Workflow

1. The user submits a question through the CLI.
2. The QA module retrieves the top five relevant verses.
3. The generation module checks each retrieved canonical verse reference against its evidence map.
4. Mapped statements are combined into an answer.
5. Supporting verse references and unmapped references are returned with the answer.
6. If no retrieved verse has mapped evidence, the system returns an insufficient-evidence response.

## 3. Implementation

Main module: `src/gitasage/generation.py`

Orchestration module: `src/gitasage/qa.py`

The answer function returns structured information including the question, answer, supporting verse references, unmapped references, grounding status, and answer method.

The evidence map contains selected verse references and explanatory statements based on the source glosses. It is a limited manually curated resource, not a complete translation or authoritative theological commentary.

## 4. Language Model Experiment

The project experimentally loaded `Qwen/Qwen2.5-0.5B-Instruct` on CPU and tested prompt-based answer generation with retrieved context.

Initial outputs contained additional claims that were not sufficiently supported by the retrieved verses. Tightening the prompt did not resolve the issue to the required standard.

Decision: Qwen is not used in the default CLI answer path. The current implementation uses deterministic evidence mapping instead.

This decision does not establish that the evidence map is free from interpretation errors. It limits the default answer to statements deliberately associated with retrieved verse references.

## 5. Validation and Tests

Automated tests cover:

- Answer construction from mapped evidence.
- Preservation of supporting verse references.
- Insufficient evidence when references are unmapped.
- Rejection of empty questions and invalid contexts.
- CLI output, question processing, and resource-loading errors.

The complete project test suite has passed 45 tests.

## 6. Limitations and Future Work

- Expand and review the evidence map using reliable translations and commentary sources.
- Add a larger question-and-reference evaluation dataset.
- Evaluate answer relevance and faithfulness with a documented human-review protocol.
- Improve query-specific synthesis rather than simply combining every mapped retrieved statement.
- Revisit language-model generation only after establishing a robust grounding evaluation process.
- Clearly distinguish source text, translation, commentary, and model-generated explanation.

def build_evidence_based_answer(question, retrieved_context):
    """Construct an answer using mapped source evidence."""

    import pandas as pd

    if not isinstance(question, str) or not question.strip():
        raise ValueError('Question must be a non-empty string.')
    if not isinstance(retrieved_context, pd.DataFrame):
        raise TypeError('Retrieved context must be a pandas DataFrame.')
    if retrieved_context.empty:
        raise ValueError('Retrieved context cannot be empty.')
    if 'verse_reference' not in retrieved_context.columns:
        raise ValueError('Missing verse_reference column.')

    evidence = {
        "2.64": "Verse 2.64 connects control of the mind with freedom from attachment and aversion while engaging the senses.",
        "6.12": "Verse 6.12 describes making the mind one-pointed and practising yoga while seated for purification of the mind.",
        "6.26": "Verse 6.26 teaches that whenever the restless mind wanders, it should be restrained and brought back to God.",
        "8.12": "Verse 8.12 describes restraining the senses, steadying the mind in the heart, and establishing the breath as part of yogic concentration.",
        "3.6": "Verse 3.6 warns that restraining the organs of action while mentally dwelling on sense objects is described as deluded conduct.",
        "18.47": "Verse 18.47 describes performing one's own prescribed duty, even imperfectly, rather than another person's prescribed duty performed perfectly, and connects duty with their innate nature.",
        "18.9": "Verse 18.9 describes performing obligatory actions as duty while relinquishing attachment and the desire for rewards.",
        "18.41": "Verse 18.41 describes duties as distributed according to nature and qualities, using traditional social categories in the source gloss.",
        "3.35": "Verse 3.35 says personal duty, even when performed imperfectly, is preferable to another person's prescribed duty.",
        "17.12": "Verse 17.12 classifies a sacrifice motivated by its results and pride as being in the mode of passion.",
        "5.23": "Verse 5.23 describes the person who withstands the force of desire and anger as a yogi and a happy person.",
        "2.63": "Verse 2.63 describes how anger leads to clouding of judgement, bewilderment of memory, destruction of intellect, and ruin.",
        "12.15": "Verse 12.15 describes a person who is free from agitation caused by pleasure, pain, fear, and anxiety.",
        "16.2": "Verse 16.2 includes absence of anger, peacefulness, compassion, and gentleness among the listed qualities.",
        "2.62": "Verse 2.62 describes a sequence in which contemplation of sense objects leads to attachment, desire, and then anger.",
        "4.20": "Verse 4.20 describes giving up attachment to the fruits of action while remaining engaged in activities.",
        "13.10": "Verse 13.10 lists non-attachment, absence of craving, and even-mindedness toward desirable and undesirable experiences.",
        "18.23": "Verse 18.23 describes action performed without attachment or aversion, and without desire for rewards as being in the mode of goodness.",
        "3.19": "Verse 3.19 instructs a person to perform their duty constantly without attachment.",
        "6.18": "Verse 6.18 describes the controlled mind remaining established in the self and being free from cravings.",
        "4.21": "Verse 4.21 describes action performed without expectations or a sense of ownership, with the mind and intellect controlled.",
        "2.60": "Verse 2.60 warns that turbulent senses can forcibly carry away the mind even of a person practising self-control and possessing discrimination."
    }

    references = retrieved_context['verse_reference'].astype(str).tolist()
    supported_statements = [evidence[ref] for ref in references if ref in evidence]
    supported_references = [ref for ref in references if ref in evidence]
    unmapped_references = [ref for ref in references if ref not in evidence]

    if not supported_statements:
        return {
            'question': question,
            'answer': 'The retrieved verses do not contain enough mapped evidence to construct a reliable answer.',
            'supporting_verses': [],
            'unmapped_references': unmapped_references,
            'grounding_status': 'insufficient_evidence'
        }

    answer = ' '.join(supported_statements)

    return {
        'question': question,
        'answer': answer,
        'supporting_verses': supported_references,
        'unmapped_references': unmapped_references,
        'grounding_status': 'evidence_based',
        'answer_method': 'deterministic_evidence_synthesis'
    }

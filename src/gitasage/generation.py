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
        "2.60": "Verse 2.60 warns that turbulent senses can forcibly carry away the mind even of a person practising self-control and possessing discrimination.",
        "2.47": "Verse 2.47 teaches that a person has a right to perform prescribed duties, but should not become attached to their results or to inaction.",
        "2.71": "Verse 2.71 describes a person who gives up material desires, possessiveness, and egoism as attaining peace.",
        "4.39": "Verse 4.39 states that a faithful person with controlled senses can attain knowledge and, having attained it, reach supreme peace.",
        "5.21": "Verse 5.21 describes finding happiness within through detachment from external sense pleasures.",
        "6.15": "Verse 6.15 describes a disciplined yogi who keeps the mind absorbed in God and attains peace and liberation.",
        "6.19": "Verse 6.19 compares the disciplined mind of a practising yogi to a lamp that does not flicker in a windless place.",
        "6.25": "Verse 6.25 describes gradually bringing the mind to rest through the intellect and determination, fixing it on God.",
        "6.47": "Verse 6.47 describes the faithful yogi whose inner mind is absorbed in God and who engages in devotion as the highest among yogis.",
        "7.2": "Verse 7.2 describes knowledge together with wisdom, presented as knowledge after which nothing further remains to be known.",
        "9.29": "Verse 9.29 describes Krishna as equally disposed toward all living beings and says that those who worship with devotion abide in Him.",
        "10.4": "Verse 10.4 lists qualities and experiences including intellect, knowledge, clarity, forgiveness, truthfulness, control of the senses and mind, joy, sorrow, fear, and courage.",
        "10.5": "Verse 10.5 lists qualities including nonviolence, equilibrium, satisfaction, austerity, and charity.",
        "10.8": "Verse 10.8 describes Krishna as the origin of all creation and says that the wise worship Him with faith and devotion after understanding this.",
        "13.19": "Verse 13.19 summarizes the field, knowledge, and the knowable, and describes a devotee who understands these as attaining Krishna's divine nature.",
        "14.24": "Verse 14.24 describes equanimity toward happiness and distress, pleasant and unpleasant experiences, and praise and blame.",
        "7.17": "Verse 7.17 describes a knowledgeable and steadfast person with exclusive devotion as especially dear to Krishna.",
        "8.8": "Verse 8.8 describes attaining the Supreme Divine Personality through constant remembrance supported by disciplined yoga practice, without the mind deviating.",
        "8.22": "Verse 8.22 states that the Supreme Divine Personality, who pervades all beings, is attainable through exclusive devotion.",
        "10.10": "Verse 10.10 describes Krishna giving divine knowledge to those who remain steadfast and engage in devotion with love, through which they come to Him.",
        "11.54": "Verse 11.54 states that Krishna can be truly known, seen, and approached through unalloyed devotion.",
        "12.20": "Verse 12.20 describes faithful devotees who follow the stated teaching with Krishna as their supreme goal as especially dear to Him."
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

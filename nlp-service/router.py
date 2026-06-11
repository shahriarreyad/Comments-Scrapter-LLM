import re


POSITIVE_MARKERS = {
    'amazing', 'beautiful', 'best', 'excellent', 'good', 'great', 'helpful',
    'love', 'peaceful', 'perfect', 'wonderful',
}
NEGATIVE_MARKERS = {
    'bad', 'broken', 'complaint', 'delay', 'down', 'expensive', 'failed',
    'late', 'poor', 'problem', 'slow', 'terrible', 'worst',
}
SAFE_ABBREVIATIONS = {'AI', 'API', 'DIU', 'LLM', 'ML', 'NLP', 'UI'}


def decide_route(analysis: dict) -> dict:
    values = [
        _confidence(analysis, 'language'),
        _confidence(analysis, 'sentiment'),
        _confidence(analysis, 'emotion'),
        _confidence(analysis, 'topic'),
    ]
    avg = sum(values) / len(values) if values else 0.0

    # Backwards compatibility for older calls that only passed confidence keys.
    if not analysis.get('text') and any(key.endswith('_confidence') for key in analysis):
        route = 'NLP_ONLY' if avg >= 0.85 else 'SEND_TO_LLM'
        return {
            'average_confidence': round(avg, 2),
            'routing_score': 0 if route == 'NLP_ONLY' else 45,
            'route': route,
            'llm_required': route != 'NLP_ONLY',
            'reasons': ['low_average_confidence'] if route != 'NLP_ONLY' else ['high_confidence_nlp'],
            'signals': {},
        }

    text = analysis.get('text') or ''
    sentiment = analysis.get('sentiment') or {}
    topic = analysis.get('topic') or {}
    entities = analysis.get('entities') or []
    risk = analysis.get('risk') or {}

    signals = {
        'mixed_sentiment': _has_mixed_sentiment(text, sentiment),
        'ambiguous_entity': _has_ambiguous_entity(text, entities),
        'sarcasm': _has_sarcasm(text),
        'long_text': len(re.findall(r'\S+', text)) > 300,
        'multi_topic': _has_multiple_strong_topics(topic),
        'low_confidence': avg < 0.75,
        'high_risk': risk.get('risk_level') == 'HIGH',
    }

    score = 0
    reasons = []

    if avg < 0.65:
        score += 30
        reasons.append('very_low_confidence')
    elif avg < 0.75:
        score += 15
        reasons.append('low_confidence')

    weighted_signals = {
        'mixed_sentiment': 45,
        'ambiguous_entity': 45,
        'sarcasm': 45,
        'long_text': 45,
        'multi_topic': 45,
        'high_risk': 45,
    }
    for signal, weight in weighted_signals.items():
        if signals.get(signal):
            score += weight
            reasons.append(signal)

    if risk.get('risk_level') == 'MEDIUM':
        score += 10
        reasons.append('medium_risk')

    llm_required = score >= 45
    if not reasons:
        reasons.append('clear_nlp_case')

    return {
        'average_confidence': round(avg, 2),
        'routing_score': min(100, score),
        'route': 'SEND_TO_LLM' if llm_required else 'NLP_ONLY',
        'llm_required': llm_required,
        'reasons': reasons,
        'signals': signals,
    }


def _confidence(analysis: dict, key: str) -> float:
    value = analysis.get(key)
    if isinstance(value, dict):
        return float(value.get('confidence', 0.0) or 0.0)
    return float(analysis.get(f'{key}_confidence', 0.0) or 0.0)


def _has_mixed_sentiment(text: str, sentiment: dict) -> bool:
    if sentiment.get('mixed_sentiment') or sentiment.get('sentiment') == 'mixed':
        return True
    lowered = (text or '').lower()
    has_positive = any(word in lowered for word in POSITIVE_MARKERS)
    has_negative = any(word in lowered for word in NEGATIVE_MARKERS)
    has_contrast = any(word in lowered.split() for word in {'but', 'however', 'though', 'although'})
    return has_positive and has_negative and has_contrast


def _has_ambiguous_entity(text: str, entities: list) -> bool:
    for entity in entities:
        if isinstance(entity, dict) and entity.get('ambiguous'):
            return True

    abbreviations = re.findall(r'\b[A-Z]{2,4}\b', text or '')
    return any(item not in SAFE_ABBREVIATIONS for item in abbreviations)


def _has_sarcasm(text: str) -> bool:
    lowered = (text or '').lower()
    positive = any(word in lowered for word in {'great', 'wonderful', 'excellent', 'perfect', 'amazing'})
    negative = any(word in lowered for word in {'late', 'delay', 'down', 'terrible', 'broken', 'only'})
    sarcasm_patterns = [
        r'wonderful\s+service.*only',
        r'great\s+.*only',
        r'perfect\s+.*late',
        r'yeah\s+right',
    ]
    return (positive and negative and 'only' in lowered) or any(re.search(pattern, lowered) for pattern in sarcasm_patterns)


def _has_multiple_strong_topics(topic: dict) -> bool:
    scores = topic.get('scores') or {}
    strong_topics = [label for label, score in scores.items() if score >= 2]
    return len(strong_topics) > 1

INTENT_KEYWORDS = {
    'complaint': ['bad', 'baje', 'beshi', 'boycott', 'broken', 'complain', 'dam', 'delay', 'down', 'expensive', 'fail', 'hate', 'issue', 'late', 'problem', 'slow', 'terrible', 'worst'],
    'question': ['how', 'ki', 'what', 'when', 'where', 'why'],
    'suggestion': ['better', 'improve', 'recommend', 'should', 'suggest'],
    'promotion': ['buy', 'offer', 'sale', 'discount'],
    'feedback': ['agree', 'beautiful', 'disagree', 'excellent', 'feedback', 'good', 'great', 'helpful', 'like', 'love'],
}


def detect_intent(text: str) -> dict:
    lowered = (text or '').lower()
    scores = {label: sum(1 for kw in kws if kw in lowered) for label, kws in INTENT_KEYWORDS.items()}
    best_label = max(scores, key=scores.get)
    best_score = scores[best_label]
    if best_score == 0:
        return {'intent': 'statement', 'confidence': 0.56, 'scores': scores}

    confidence = 0.62 + min(0.28, best_score * 0.10)
    return {'intent': best_label, 'confidence': round(confidence, 2), 'scores': scores}

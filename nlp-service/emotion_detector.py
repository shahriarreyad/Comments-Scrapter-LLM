EMOTION_KEYWORDS = {
    'anger': ['angry', 'baje', 'boycott', 'furious', 'hate', 'mad', 'unfair', 'worst'],
    'joy': ['beautiful', 'excellent', 'great', 'happy', 'helpful', 'love', 'peaceful', 'sundor'],
    'sadness': ['bad', 'cry', 'disappointed', 'failed', 'poor', 'sad', 'terrible'],
    'fear': ['afraid', 'danger', 'risk', 'scared', 'unsafe', 'worried'],
    'surprise': ['unexpected', 'surprising', 'wow'],
}


def detect_emotion(text: str) -> dict:
    lowered = (text or '').lower()
    scores = {label: sum(1 for kw in words if kw in lowered) for label, words in EMOTION_KEYWORDS.items()}
    best_label = max(scores, key=lambda label: scores[label])
    confidence = 0.68 + min(0.22, scores[best_label] * 0.12)

    if scores[best_label] == 0:
        best_label = 'neutral'
        confidence = 0.64

    return {'emotion': best_label, 'confidence': round(confidence, 2), 'scores': scores}

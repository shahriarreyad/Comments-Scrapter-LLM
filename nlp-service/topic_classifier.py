TOPIC_KEYWORDS = {
    'education': ['campus', 'class', 'course', 'diu', 'exam', 'faculty', 'instructor', 'lecture', 'library', 'student', 'teacher', 'workshop'],
    'food pricing': ['canteen', 'cheap', 'cost', 'dam', 'expensive', 'food', 'khabar', 'meal', 'price', 'rice'],
    'internet service': ['connection', 'internet', 'network', 'server', 'wifi'],
    'transportation': ['bus', 'parking', 'ride', 'traffic', 'transport'],
    'administration': ['admin', 'admission', 'authority', 'management', 'office', 'registration'],
    'website': ['app', 'bug', 'login', 'portal', 'software', 'website'],
    'hostel': ['dorm', 'hall', 'hostel', 'mess', 'room'],
    'technology': ['ai', 'computer', 'data', 'llm', 'ml', 'project', 'software', 'tech'],
    'politics': ['election', 'government', 'minister', 'policy', 'vote'],
    'business': ['brand', 'business', 'market', 'profit', 'sale'],
    'sports': ['cricket', 'football', 'goal', 'match', 'team'],
}


def classify_topic(text: str) -> dict:
    lowered = (text or '').lower()
    scores = {label: sum(1 for kw in kws if kw in lowered) for label, kws in TOPIC_KEYWORDS.items()}
    best_label = max(scores, key=scores.get)
    best_score = scores[best_label]
    matched_topics = [label for label, score in scores.items() if score > 0]
    confidence = 0.70 + min(0.22, best_score * 0.10)

    if best_score == 0:
        best_label = 'general'
        confidence = 0.58

    return {
        'topic': best_label,
        'confidence': round(confidence, 2),
        'scores': scores,
        'matched_topics': matched_topics,
    }

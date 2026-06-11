import re

POSITIVE_WORDS = {
    'agree', 'amazing', 'awesome', 'beautiful', 'best', 'better', 'clear',
    'excellent', 'good', 'great', 'happy', 'helpful', 'improved', 'like',
    'love', 'peaceful', 'perfect', 'positive', 'smooth', 'sundor', 'thanks',
    'useful', 'well',
}
NEGATIVE_WORDS = {
    'angry', 'awful', 'bad', 'baje', 'beshi', 'boycott', 'broken', 'cheap',
    'complain', 'confusing', 'dam', 'delay', 'delayed', 'disappointed',
    'dislike', 'down', 'expensive', 'fail', 'failed', 'failing', 'hate',
    'issue', 'late', 'negative', 'not', 'poor', 'problem', 'slow',
    'terrible', 'ugly', 'unfair', 'worst',
}
NEGATIVE_PHRASES = {
    'not good', 'not working', 'too expensive', 'hoye geche', 'kharap lagse',
    'need improvement', 'needs improvement', '5 hours late',
}
POSITIVE_PHRASES = {
    'very good', 'very helpful', 'well organized', 'highly recommended',
    'khub beautiful', 'onek sundor',
}
NEGATIONS = {'not', 'no', 'never', 'without'}
CONTRAST_WORDS = {'but', 'however', 'though', 'although'}


def analyze_sentiment(text: str) -> dict:
    lowered = (text or '').lower()
    words = re.findall(r"[a-zA-Z][a-zA-Z']+", lowered)

    positive_hits = [w for w in words if w in POSITIVE_WORDS]
    negative_hits = [w for w in words if w in NEGATIVE_WORDS]

    positive_phrase_hits = [phrase for phrase in POSITIVE_PHRASES if phrase in lowered]
    negative_phrase_hits = [phrase for phrase in NEGATIVE_PHRASES if phrase in lowered]

    positive = len(positive_hits) + (2 * len(positive_phrase_hits))
    negative = len(negative_hits) + (2 * len(negative_phrase_hits))

    for idx, word in enumerate(words[:-1]):
        if word in NEGATIONS and words[idx + 1] in POSITIVE_WORDS:
            positive = max(0, positive - 1)
            negative += 1

    mixed = positive > 0 and negative > 0
    has_contrast = any(word in words for word in CONTRAST_WORDS)

    if positive > negative:
        label = 'positive'
        confidence = 0.78 + min(0.17, (positive - negative) * 0.05 + positive * 0.02)
    elif negative > positive:
        label = 'negative'
        confidence = 0.78 + min(0.17, (negative - positive) * 0.05 + negative * 0.02)
    elif mixed or has_contrast:
        label = 'mixed'
        confidence = 0.76
    else:
        label = 'neutral'
        confidence = 0.70

    if mixed and has_contrast:
        label = 'mixed'
        confidence = max(confidence, 0.82)

    return {
        'sentiment': label,
        'confidence': round(min(confidence, 0.98), 2),
        'positive_hits': sorted(set(positive_hits + positive_phrase_hits)),
        'negative_hits': sorted(set(negative_hits + negative_phrase_hits)),
        'sentiment_score': positive - negative,
        'mixed_sentiment': mixed,
    }

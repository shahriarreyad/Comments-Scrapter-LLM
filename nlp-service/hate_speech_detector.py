HATE_WORDS = {'abuse', 'bloody', 'boka', 'hate', 'idiot', 'kill', 'stupid'}


def detect_hate_speech(text: str) -> dict:
    lowered = (text or '').lower().split()
    hits = [w for w in lowered if w in HATE_WORDS]
    hate_score = min(0.98, 0.05 + 0.15 * len(hits))
    return {
        'hate_speech': bool(hits),
        'confidence': round(hate_score, 2),
        'hits': sorted(set(hits)),
    }

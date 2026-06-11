TOXIC_WORDS = {'abuse', 'bloody', 'boka', 'bomb', 'boycott', 'damn', 'hate', 'idiot', 'kill', 'stupid', 'trash'}


def detect_toxicity(text: str) -> dict:
    lowered = (text or '').lower().split()
    toxic_hits = [w for w in lowered if w in TOXIC_WORDS]
    toxicity_score = min(0.95, 0.08 + 0.12 * len(toxic_hits))
    confidence = round(min(0.98, 0.78 + 0.05 * len(toxic_hits)), 2)
    hate_speech = any(w in {'hate', 'kill'} for w in toxic_hits)
    return {
        'toxicity_score': round(toxicity_score, 2),
        'confidence': confidence,
        'hate_speech': hate_speech,
        'toxic_hits': sorted(set(toxic_hits)),
    }

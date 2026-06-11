import re

try:
    import spacy
except Exception:
    spacy = None

KNOWN_ENTITY_PATTERN = re.compile(
    r'\b(?:Green Garden|DIU|Daffodil International University|Facebook|Google|Apple|Nike|AI Workshop|Workshop|GG)\b',
    re.IGNORECASE,
)
ENTITY_STOPWORDS = {
    'a', 'ai', 'amazing', 'comments', 'content', 'eta', 'exactly', 'hope',
    'learned', 'really', 'sobai', 'the', 'this', 'today', 'very',
}
_SPACY_MODEL = None


def extract_entities(text: str) -> dict:
    entities = []
    seen = set()
    text = text or ''

    if spacy is not None:
        try:
            global _SPACY_MODEL
            if _SPACY_MODEL is None:
                _SPACY_MODEL = spacy.load('en_core_web_sm')
            nlp = _SPACY_MODEL
            doc = nlp(text)
            for ent in doc.ents:
                entity_type = _normalize_entity_type(ent.label_)
                value = ent.text.strip()
                if not _valid_entity(value):
                    continue
                key = (value.lower(), entity_type)
                if key not in seen:
                    entities.append({'type': entity_type, 'value': value, 'confidence': 0.82})
                    seen.add(key)
        except Exception:
            pass

    for match in KNOWN_ENTITY_PATTERN.finditer(text):
        raw = match.group(0)
        value = _normalize_known_entity(raw)
        entity_type = 'ambiguous' if raw.upper() == 'GG' else ('event' if 'workshop' in value.lower() else 'organization')
        key = (value.lower(), entity_type)
        if key not in seen:
            entity = {'type': entity_type, 'value': value, 'confidence': 0.92}
            if raw.upper() == 'GG':
                entity['ambiguous'] = True
                entity['candidates'] = ['Green Garden', 'General Group', 'Unknown abbreviation']
                entity['confidence'] = 0.55
            entities.append(entity)
            seen.add(key)

    for chunk in re.findall(r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b', text):
        if not _valid_entity(chunk):
            continue
        if len(chunk.split()) == 1:
            continue
        if chunk.lower() not in {item['value'].lower() for item in entities}:
            entities.append({'type': 'organization', 'value': chunk, 'confidence': 0.68})

    return {'entities': entities[:8]}


def _valid_entity(value: str) -> bool:
    cleaned = (value or '').strip(" .,!?:;\"'")
    if not cleaned or len(cleaned) < 2:
        return False
    if cleaned.lower() in ENTITY_STOPWORDS:
        return False
    if len(cleaned.split()) == 1 and cleaned.isupper() and len(cleaned) <= 2 and cleaned not in {'GG'}:
        return False
    if re.fullmatch(r'[a-z]+(?:\s+[a-z]+)*', cleaned):
        return False
    return True


def _normalize_known_entity(value: str) -> str:
    lowered = value.lower()
    if lowered == 'diu' or 'daffodil' in lowered:
        return 'DIU'
    if lowered == 'gg':
        return 'GG'
    if lowered == 'green garden':
        return 'Green Garden'
    if lowered == 'ai workshop':
        return 'AI Workshop'
    return value.strip()


def _normalize_entity_type(label: str) -> str:
    mapping = {
        'PERSON': 'person',
        'ORG': 'organization',
        'GPE': 'location',
        'LOC': 'location',
        'EVENT': 'event',
        'PRODUCT': 'brand',
        'FAC': 'location',
        'NORP': 'organization',
    }
    return mapping.get(label, 'organization')

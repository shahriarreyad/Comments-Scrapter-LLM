import re
from pathlib import Path

try:
    import fasttext
except Exception:
    fasttext = None

try:
    from langdetect import detect, DetectorFactory
except Exception:
    detect = None
    DetectorFactory = None

BENGALI_RANGE = re.compile(r'[\u0980-\u09FF]')
ENGLISH_RANGE = re.compile(r'[A-Za-z]')
BANGGLISH_HINTS = (
    'abar', 'ajke', 'ami', 'amra', 'beshi', 'bujhte', 'dam', 'dekhlam',
    'dorkar', 'e', 'er', 'eta', 'eto', 'geche', 'hoye', 'jeno', 'kaj',
    'khabar', 'khub', 'ki', 'korlo', 'korse', 'korte', 'koro', 'lagse',
    'onek', 'parbe', 'prothom', 'ta', 'tai', 'tumi',
)
MODEL_PATH = Path(__file__).resolve().parent / 'models' / 'lid.176.bin'
_FASTTEXT_MODEL = None

if DetectorFactory is not None:
    DetectorFactory.seed = 0


def detect_language(text: str) -> dict:
    cleaned = re.sub(r'\s+', ' ', text or '').strip()
    if not cleaned:
        return {'language': 'english', 'confidence': 0.0}

    words = re.findall(r'[A-Za-z]+(?:\'[A-Za-z]+)?|[\u0980-\u09FF]+', cleaned)
    bangla_words = [w for w in words if BENGALI_RANGE.search(w)]
    english_words = [w for w in words if ENGLISH_RANGE.fullmatch(w)]
    bangla_chars = len(BENGALI_RANGE.findall(cleaned))
    english_chars = len(ENGLISH_RANGE.findall(cleaned))

    # FastText model path is optional, but when present it provides better language identification.
    if fasttext is not None and MODEL_PATH.exists():
        try:
            global _FASTTEXT_MODEL
            if _FASTTEXT_MODEL is None:
                _FASTTEXT_MODEL = fasttext.load_model(str(MODEL_PATH))
            labels, scores = _FASTTEXT_MODEL.predict(cleaned, k=1)
            label, confidence = labels[0], float(scores[0])
            language = _map_fasttext_label(label)
            lower_cleaned = cleaned.lower()
            hint_hits = sum(1 for hint in BANGGLISH_HINTS if re.search(rf'\b{re.escape(hint)}\b', lower_cleaned))
            english_ratio = english_chars / max(1, len(cleaned.replace(' ', '')))
            if (language in {'english', 'bangla'}) and hint_hits >= 1 and (english_ratio >= 0.55 or len(english_words) >= 2):
                language = 'banglish'
                confidence = max(confidence, 0.86)
            elif language == 'bangla' and bangla_chars and english_chars:
                language = 'banglish'
            return {'language': language, 'confidence': round(min(0.99, confidence), 2)}
        except Exception:
            pass

    if detect is not None:
        try:
            label = detect(cleaned)
            confidence = 0.92 if label in {'en', 'bn'} else 0.86
            language = _map_langdetect_label(label)
            lower_cleaned = cleaned.lower()
            hint_hits = sum(1 for hint in BANGGLISH_HINTS if re.search(rf'\b{re.escape(hint)}\b', lower_cleaned))
            english_ratio = english_chars / max(1, len(cleaned.replace(' ', '')))
            if hint_hits >= 1 and (english_ratio >= 0.55 or len(english_words) >= 2):
                language = 'banglish'
            elif bangla_chars and english_chars:
                language = 'banglish'
            return {'language': language, 'confidence': round(confidence, 2)}
        except Exception:
            pass

    if bangla_chars and english_chars:
        bangla_ratio = len(bangla_words) / max(1, len(words))
        english_ratio = len(english_words) / max(1, len(words))
        if bangla_ratio >= 0.35 and english_ratio >= 0.35:
            return {'language': 'banglish', 'confidence': 0.92}
        if bangla_ratio >= 0.7:
            return {'language': 'bangla', 'confidence': 0.94}

    if bangla_chars:
        return {'language': 'bangla', 'confidence': 0.94}

    lower_cleaned = cleaned.lower()
    hint_hits = sum(1 for hint in BANGGLISH_HINTS if re.search(rf'\b{re.escape(hint)}\b', lower_cleaned))
    english_ratio = english_chars / max(1, len(cleaned.replace(' ', '')))
    if hint_hits >= 1 and (english_ratio >= 0.55 or len(english_words) >= 2):
        return {'language': 'banglish', 'confidence': 0.86}
    if english_ratio >= 0.9 or len(english_words) >= 2:
        return {'language': 'english', 'confidence': 0.95}

    return {'language': 'english', 'confidence': 0.83}


def _map_fasttext_label(label: str) -> str:
    normalized = label.lower().replace('__label__', '')
    if normalized.startswith('en'):
        return 'english'
    if normalized.startswith('bn') or normalized.startswith('bangla'):
        return 'bangla'
    return 'english'


def _map_langdetect_label(label: str) -> str:
    if label.startswith('bn'):
        return 'bangla'
    if label.startswith('en'):
        return 'english'
    return 'english'

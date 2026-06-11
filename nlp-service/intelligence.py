from collections import Counter, defaultdict
from datetime import datetime, timezone
import re


COMPLAINT_TYPES = {
    'Food Price': {
        'canteen', 'cost', 'dam', 'expensive', 'food', 'khabar', 'meal',
        'overpriced', 'price', 'rice',
    },
    'Transportation': {'bus', 'parking', 'ride', 'traffic', 'transport'},
    'Service Quality': {'behavior', 'delay', 'late', 'service'},
    'Internet': {'connection', 'down', 'internet', 'network', 'server', 'slow', 'wifi'},
    'Teacher': {'class', 'faculty', 'instructor', 'lecture', 'lecturer', 'sir', 'teacher'},
    'Administration': {'admin', 'admission', 'authority', 'management', 'office', 'registration'},
    'Website': {'app', 'bug', 'crash', 'failing', 'login', 'portal', 'software', 'website'},
    'Hostel': {'dorm', 'hall', 'hostel', 'mess', 'room', 'seat'},
    'Library': {'book', 'library', 'reading'},
}

COMPLAINT_CUES = {
    'bad', 'baje', 'beshi', 'broken', 'complain', 'delay', 'down', 'expensive',
    'fail', 'failed', 'failing', 'hate', 'issue', 'kharap', 'late', 'need',
    'needs', 'problem', 'slow', 'terrible', 'unfair', 'worst',
}
URGENT_CUES = {
    'asap', 'danger', 'down', 'emergency', 'immediately', 'now', 'outage',
    'urgent', 'without',
}
POSITIVE_IMPACT_TOPICS = {'education', 'technology', 'campus life'}
OPERATIONAL_TOPICS = {'food pricing', 'internet service', 'transportation', 'administration', 'website', 'hostel'}


def utc_timestamp() -> str:
    return datetime.now(timezone.utc).isoformat()


def classify_complaint(text: str, sentiment: dict, intent: dict, topic: dict) -> dict:
    lowered = (text or '').lower()
    tokens = set(re.findall(r"[a-zA-Z][a-zA-Z']+", lowered))
    has_complaint_signal = (
        intent.get('intent') == 'complaint'
        or sentiment.get('sentiment') == 'negative'
        or bool(tokens & COMPLAINT_CUES)
    )

    if not has_complaint_signal:
        return {'complaint_type': None, 'confidence': 0.0, 'matched_terms': []}

    scores = {}
    matched = {}
    for label, keywords in COMPLAINT_TYPES.items():
        hits = sorted(keyword for keyword in keywords if keyword in tokens or keyword in lowered)
        scores[label] = len(hits)
        matched[label] = hits

    best_label = max(scores, key=scores.get)
    best_score = scores[best_label]
    if best_score == 0:
        topic_name = topic.get('topic')
        if topic_name in {'food pricing', 'internet service', 'transportation', 'administration', 'website', 'hostel'}:
            best_label = _title(topic_name)
            best_score = 1
        else:
            best_label = 'General Complaint'

    confidence = 0.58 + min(0.34, best_score * 0.11)
    return {
        'complaint_type': best_label,
        'confidence': round(confidence, 2),
        'matched_terms': matched.get(best_label, []),
    }


def calculate_risk(toxicity: dict, hate: dict, sentiment: dict, emotion: dict) -> dict:
    toxicity_score = _as_float(toxicity.get('toxicity_score'))
    hate_score = _as_float(hate.get('confidence')) if hate.get('hate_speech') else 0.0
    sentiment_label = sentiment.get('sentiment')
    emotion_label = emotion.get('emotion')

    score = toxicity_score * 45
    score += hate_score * 35
    if sentiment_label == 'negative':
        score += 18
    elif sentiment_label == 'mixed':
        score += 10
    if emotion_label == 'anger':
        score += 14
    elif emotion_label in {'fear', 'sadness'}:
        score += 8

    toxic_hits = toxicity.get('toxic_hits') or []
    if toxic_hits:
        score += min(12, len(toxic_hits) * 4)

    score = round(_clamp(score, 0, 100))
    if score >= 65:
        level = 'HIGH'
    elif score >= 35:
        level = 'MEDIUM'
    else:
        level = 'LOW'

    factors = []
    if toxicity_score >= 0.35:
        factors.append('toxicity')
    if hate.get('hate_speech'):
        factors.append('hate_speech')
    if sentiment_label in {'negative', 'mixed'}:
        factors.append(f'{sentiment_label}_sentiment')
    if emotion_label in {'anger', 'fear', 'sadness'}:
        factors.append(f'{emotion_label}_emotion')

    return {'risk_score': score, 'risk_level': level, 'risk_factors': factors}


def calculate_urgency(text: str, sentiment: dict, emotion: dict, intent: dict, complaint: dict, risk: dict) -> dict:
    lowered = (text or '').lower()
    tokens = set(re.findall(r"[a-zA-Z][a-zA-Z']+", lowered))

    score = 8
    if intent.get('intent') == 'complaint':
        score += 24
    if sentiment.get('sentiment') == 'negative':
        score += 20
    elif sentiment.get('sentiment') == 'mixed':
        score += 10
    if emotion.get('emotion') == 'anger':
        score += 20
    elif emotion.get('emotion') in {'fear', 'sadness'}:
        score += 10

    urgent_hits = sorted(cue for cue in URGENT_CUES if cue in tokens or cue in lowered)
    score += min(28, len(urgent_hits) * 12)

    complaint_type = complaint.get('complaint_type')
    if complaint_type in {'Internet', 'Transportation', 'Website', 'Administration'}:
        score += 8
    if risk.get('risk_level') == 'HIGH':
        score += 14
    elif risk.get('risk_level') == 'MEDIUM':
        score += 7

    score = round(_clamp(score, 0, 100))
    if score >= 75:
        label = 'Urgent'
    elif score >= 45:
        label = 'Watch'
    else:
        label = 'Normal'

    return {'urgency_score': score, 'urgency_label': label, 'urgent_terms': urgent_hits}


def calculate_impact(topic: dict, sentiment: dict, intent: dict, entities: list, complaint: dict, risk: dict) -> dict:
    topic_name = topic.get('topic') or 'general'
    score = 44

    if topic_name in POSITIVE_IMPACT_TOPICS:
        score += 22
    elif topic_name in OPERATIONAL_TOPICS:
        score += 16
    elif topic_name != 'general':
        score += 10

    if sentiment.get('sentiment') == 'positive':
        score += 14
    elif sentiment.get('sentiment') == 'mixed':
        score += 8
    elif sentiment.get('sentiment') == 'negative':
        score += 4

    if intent.get('intent') in {'feedback', 'suggestion'}:
        score += 10
    if complaint.get('complaint_type'):
        score += 8
    score += min(12, len(entities or []) * 4)

    if risk.get('risk_level') == 'HIGH':
        score -= 18
    elif risk.get('risk_level') == 'MEDIUM':
        score -= 8

    score = round(_clamp(score, 0, 100))
    if score >= 75:
        label = 'High'
    elif score >= 45:
        label = 'Moderate'
    else:
        label = 'Low'

    return {'impact_score': score, 'impact_label': label}


def build_topic_trend(existing_results: list, current_topic: str) -> dict:
    topic = current_topic or 'general'
    previous_count = sum(1 for item in existing_results if item.get('topic') == topic)
    current_count = previous_count + 1
    if previous_count == 0:
        change_pct = 100
        summary = f'{_title(topic)} is appearing for the first tracked time in stored analyses.'
    else:
        change_pct = round(((current_count - previous_count) / previous_count) * 100)
        summary = f'{_title(topic)} discussions increased by {change_pct}% across stored analyses.'

    return {
        'topic': topic,
        'previous_count': previous_count,
        'current_count': current_count,
        'change_count': current_count - previous_count,
        'change_pct': change_pct,
        'direction': 'increased',
        'summary': summary,
    }


def build_entity_intelligence(existing_results: list, entities: list, sentiment: str, complaint_type: str | None) -> list:
    current_names = [_entity_name(entity) for entity in entities]
    current_names = [name for name in current_names if name]
    if not current_names:
        return []

    rows = _aggregate_entities(existing_results)
    for name in current_names:
        key = name.lower()
        rows[key]['name'] = name
        rows[key]['mentions'] += 1
        if sentiment == 'positive':
            rows[key]['positive'] += 1
        elif sentiment == 'negative':
            rows[key]['negative'] += 1
        elif sentiment == 'mixed':
            rows[key]['mixed'] += 1
        if complaint_type:
            rows[key]['complaints'] += 1

    return sorted(
        [dict(value) for key, value in rows.items() if value.get('name', '').lower() in {n.lower() for n in current_names}],
        key=lambda item: item['mentions'],
        reverse=True,
    )


def summarize_entity_intelligence(results: list) -> list:
    rows = _aggregate_entities(results)
    return sorted((dict(value) for value in rows.values()), key=lambda item: item['mentions'], reverse=True)[:12]


def summarize_topic_trends(results: list) -> list:
    if not results:
        return []

    midpoint = max(1, len(results) // 2)
    previous = results[:midpoint]
    current = results[midpoint:]
    if not current:
        current = results
        previous = []

    previous_counts = Counter(item.get('topic') or 'general' for item in previous)
    current_counts = Counter(item.get('topic') or 'general' for item in current)
    all_topics = set(previous_counts) | set(current_counts)
    trends = []
    for topic in all_topics:
        prev = previous_counts.get(topic, 0)
        curr = current_counts.get(topic, 0)
        if prev == 0:
            change_pct = 100 if curr else 0
        else:
            change_pct = round(((curr - prev) / prev) * 100)
        if curr > prev:
            direction = 'increased'
        elif curr < prev:
            direction = 'decreased'
        else:
            direction = 'stable'
        trends.append({
            'topic': topic,
            'previous_count': prev,
            'current_count': curr,
            'change_pct': change_pct,
            'direction': direction,
            'summary': f'{_title(topic)} discussions {direction} by {abs(change_pct)}%.',
        })

    return sorted(trends, key=lambda item: (item['current_count'], abs(item['change_pct'])), reverse=True)[:8]


def build_local_intelligence(text: str, language: str, sentiment: str, topic: str, complaint_type: str | None, risk: dict, urgency: dict, impact: dict, trend: dict) -> dict:
    topic_label = _title(topic)
    if complaint_type:
        insight = (
            f'{complaint_type} complaints are being detected inside {topic_label} discussion. '
            f'Urgency is {urgency["urgency_score"]}/100 and risk is {risk["risk_level"]}.'
        )
    elif sentiment == 'positive':
        insight = f'Users are reacting positively to {topic_label} content, with community impact at {impact["impact_score"]}/100.'
    elif sentiment == 'mixed':
        insight = f'The post contains mixed sentiment around {topic_label}, so it may need contextual review before action.'
    else:
        insight = f'This {language} post is mainly about {topic_label} and currently carries {risk["risk_level"]} risk.'

    if trend and trend.get('summary'):
        insight = f'{insight} {trend["summary"]}'

    if risk.get('risk_level') == 'HIGH':
        recommendation = 'Escalate for human review and prepare a response before the discussion spreads.'
    elif urgency.get('urgency_score', 0) >= 75:
        recommendation = f'Route this {complaint_type or topic_label} issue to the responsible team immediately.'
    elif complaint_type:
        recommendation = f'Track recurring {complaint_type.lower()} complaints and publish a clear follow-up update.'
    elif topic == 'education' and sentiment == 'positive':
        recommendation = 'Organize more workshops or learning activities around this theme.'
    else:
        recommendation = f'Continue monitoring {topic_label} and compare future posts against this baseline.'

    summary = _compact_summary(text)
    return {'summary': summary, 'insight': insight, 'recommendation': recommendation}


def _aggregate_entities(results: list) -> defaultdict:
    rows = defaultdict(lambda: {'name': '', 'mentions': 0, 'positive': 0, 'negative': 0, 'mixed': 0, 'complaints': 0})
    for item in results or []:
        sentiment = (item.get('sentiment') or '').lower()
        complaint_type = item.get('complaint_type')
        for entity in item.get('entities') or []:
            name = _entity_name(entity)
            if not name:
                continue
            key = name.lower()
            rows[key]['name'] = name
            rows[key]['mentions'] += 1
            if sentiment == 'positive':
                rows[key]['positive'] += 1
            elif sentiment == 'negative':
                rows[key]['negative'] += 1
            elif sentiment == 'mixed':
                rows[key]['mixed'] += 1
            if complaint_type:
                rows[key]['complaints'] += 1
    return rows


def _entity_name(entity) -> str:
    if isinstance(entity, dict):
        return str(entity.get('value') or '').strip()
    return str(entity or '').strip()


def _compact_summary(text: str) -> str:
    cleaned = re.sub(r'\s+', ' ', text or '').strip()
    if not cleaned:
        return 'No post text was provided.'
    if len(cleaned) <= 150:
        return cleaned
    return cleaned[:147].rstrip() + '...'


def _as_float(value) -> float:
    try:
        return float(value)
    except Exception:
        return 0.0


def _clamp(value: float, lower: float, upper: float) -> float:
    return max(lower, min(upper, value))


def _title(value: str) -> str:
    return str(value or 'general').replace('_', ' ').title()

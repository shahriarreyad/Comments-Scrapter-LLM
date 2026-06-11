import json
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from language_detector import detect_language
from sentiment_analyzer import analyze_sentiment
from emotion_detector import detect_emotion
from topic_classifier import classify_topic
from ner_extractor import extract_entities
from toxicity_detector import detect_toxicity
from hate_speech_detector import detect_hate_speech
from intent_detector import detect_intent
from embedding_generator import generate_embedding
from router import decide_route
from ai_service import generate_ai_output
from intelligence import (
    build_entity_intelligence,
    build_local_intelligence,
    build_topic_trend,
    calculate_impact,
    calculate_risk,
    calculate_urgency,
    classify_complaint,
    summarize_entity_intelligence,
    summarize_topic_trends,
    utc_timestamp,
)

app = FastAPI(title='Social Media Intelligence Engine', version='2.0.0')
app.add_middleware(
    CORSMiddleware,
    allow_origins=['*'],
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'],
)
DATA_FILE = Path(__file__).resolve().parent / 'data' / 'sample_posts.json'
OUTPUT_FILE = Path(__file__).resolve().parent / 'output' / 'results.json'


class PostRequest(BaseModel):
    post_id: str
    text: str


@app.get('/health')
def health():
    return {'status': 'ok', 'service': 'social-media-intelligence-engine', 'version': '2.0.0'}


def _load_existing_results() -> list:
    try:
        existing = json.loads(OUTPUT_FILE.read_text(encoding='utf-8')) if OUTPUT_FILE.exists() else []
    except Exception:
        existing = []
    return existing if isinstance(existing, list) else []


def _build_result(payload: PostRequest):
    text = payload.text or ''
    existing = _load_existing_results()
    existing_without_current = [item for item in existing if item.get('post_id') != payload.post_id]

    language = detect_language(text)
    sentiment = analyze_sentiment(text)
    emotion = detect_emotion(text)
    topic = classify_topic(text)
    entities_payload = extract_entities(text)
    entities = entities_payload['entities']
    toxicity = detect_toxicity(text)
    hate = detect_hate_speech(text)
    intent = detect_intent(text)
    embedding = generate_embedding(text)

    complaint = classify_complaint(text, sentiment, intent, topic)
    risk = calculate_risk(toxicity, hate, sentiment, emotion)
    urgency = calculate_urgency(text, sentiment, emotion, intent, complaint, risk)
    impact = calculate_impact(topic, sentiment, intent, entities, complaint, risk)
    trend = build_topic_trend(existing_without_current, topic['topic'])

    route_info = decide_route({
        'text': text,
        'language': language,
        'sentiment': sentiment,
        'emotion': emotion,
        'topic': topic,
        'entities': entities,
        'risk': risk,
    })

    local_brief = build_local_intelligence(
        text=text,
        language=language['language'],
        sentiment=sentiment['sentiment'],
        topic=topic['topic'],
        complaint_type=complaint['complaint_type'],
        risk=risk,
        urgency=urgency,
        impact=impact,
        trend=trend,
    )
    ai_output = {
        'summary': local_brief['summary'],
        'insight': local_brief['insight'],
        'recommendations': local_brief['recommendation'],
        'llm_provider': 'NLP_ONLY',
        'model': 'Local NLP Intelligence',
        'llm_status': 'Not Sent To LLM',
        'local_llm_enabled': False,
        'local_llm_status': 'not_required',
        'gemini_enabled': False,
        'gemini_status': 'not_used',
    }
    if route_info['llm_required']:
        ai_context = {
            'language': language['language'],
            'sentiment': sentiment['sentiment'],
            'emotion': emotion['emotion'],
            'topic': topic['topic'],
            'intent': intent['intent'],
            'risk_level': risk['risk_level'],
            'urgency_score': urgency['urgency_score'],
            'impact_score': impact['impact_score'],
            'complaint_type': complaint['complaint_type'],
            'routing_reasons': route_info['reasons'],
        }
        ai_output = generate_ai_output(text, language['language'], sentiment['sentiment'], topic['topic'], ai_context)
        if ai_output.get('llm_provider') == 'Local Fallback':
            ai_output['summary'] = local_brief['summary']
            ai_output['insight'] = local_brief['insight']
            ai_output['recommendations'] = local_brief['recommendation']

    entity_values = [item['value'] for item in entities]
    entity_intelligence = build_entity_intelligence(
        existing_without_current,
        entities,
        sentiment['sentiment'],
        complaint['complaint_type'],
    )

    result = {
        'post_id': payload.post_id,
        'analyzed_at': utc_timestamp(),
        'language': language['language'],
        'language_confidence': language['confidence'],
        'sentiment': sentiment['sentiment'],
        'sentiment_confidence': sentiment['confidence'],
        'emotion': emotion['emotion'],
        'emotion_confidence': emotion['confidence'],
        'topic': topic['topic'],
        'topic_confidence': topic['confidence'],
        'intent': intent['intent'],
        'intent_confidence': intent['confidence'],
        'entities': entity_values,
        'entities_detailed': entities,
        'toxicity_score': toxicity['toxicity_score'],
        'toxicity_confidence': toxicity.get('confidence', 0.0),
        'hate_speech': hate['hate_speech'],
        'hate_speech_confidence': hate['confidence'],
        'risk_score': risk['risk_score'],
        'risk_level': risk['risk_level'],
        'risk_factors': risk['risk_factors'],
        'urgency_score': urgency['urgency_score'],
        'urgency_label': urgency['urgency_label'],
        'impact_score': impact['impact_score'],
        'impact_label': impact['impact_label'],
        'complaint_type': complaint['complaint_type'],
        'complaint_confidence': complaint['confidence'],
        'embedding': embedding['embedding'],
        'confidence': route_info['average_confidence'],
        'routing_score': route_info['routing_score'],
        'routing_reasons': route_info['reasons'],
        'routing_signals': route_info['signals'],
        'route': route_info['route'],
        'llm_required': route_info['llm_required'],
        'summary': ai_output['summary'],
        'insight': ai_output['insight'],
        'recommendation': ai_output['recommendations'],
        'llm_status': ai_output['llm_status'],
        'llm_provider': ai_output['llm_provider'],
        'model': ai_output['model'],
        'local_llm_enabled': ai_output['local_llm_enabled'],
        'local_llm_status': ai_output['local_llm_status'],
        'gemini_enabled': ai_output['gemini_enabled'],
        'gemini_status': ai_output['gemini_status'],
        'trend': trend,
        'entity_intelligence': entity_intelligence,
    }

    OUTPUT_FILE.parent.mkdir(exist_ok=True)
    existing_without_current.append(result)
    OUTPUT_FILE.write_text(json.dumps(existing_without_current, ensure_ascii=False, indent=2), encoding='utf-8')

    return result


@app.post('/analyze')
def analyze(payload: PostRequest):
    return _build_result(payload)


@app.get('/sample')
def sample_analysis():
    posts = json.loads(DATA_FILE.read_text(encoding='utf-8'))
    OUTPUT_FILE.parent.mkdir(exist_ok=True)
    OUTPUT_FILE.write_text('[]', encoding='utf-8')

    results = []
    for item in posts:
        result = _build_result(PostRequest(post_id=item['post_id'], text=item['text']))
        results.append(result)

    OUTPUT_FILE.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding='utf-8')
    return {'posts': results, 'results_file': str(OUTPUT_FILE)}


@app.get('/results')
def stored_results():
    existing = _load_existing_results()

    return {
        'results': existing,
        'count': len(existing),
        'trends': summarize_topic_trends(existing),
        'entity_intelligence': summarize_entity_intelligence(existing),
    }

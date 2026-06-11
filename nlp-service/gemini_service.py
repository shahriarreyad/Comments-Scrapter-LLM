import os
import re

try:
    from google import genai
except Exception:
    genai = None


class GeminiService:
    def __init__(self):
        self.enabled = bool(os.getenv('GOOGLE_API_KEY')) and genai is not None
        if self.enabled:
            self.client = genai.Client(api_key=os.getenv('GOOGLE_API_KEY'))

    def generate(self, text: str, language: str, sentiment: str, topic: str):
        if self.enabled:
            try:
                prompt = (
                    'Analyze this social media post and return ONLY JSON. '
                    'Provide: summary, insight, topic, intent, entities, risk_level, recommendation. '
                    'Keep the summary human-readable and actionable. '
                    '\nText: ' + text + '\n'
                    'Language: ' + language + '\n'
                    'Sentiment: ' + sentiment + '\n'
                    'Topic: ' + topic + '\n'
                    'Respond in JSON with keys summary, insight, topic, intent, entities, risk_level, recommendation.'
                )
                response = self.client.models.generate_content(
                    model='gemini-2.5-flash',
                    contents=prompt,
                )
                text_out = getattr(response, 'text', '') or ''
                parsed = self._parse_json_response(text_out)
                if parsed:
                    summary = parsed.get('summary') or self._fallback_summary(text)
                    insight = parsed.get('insight') or parsed.get('intent') or 'Gemini generated a structured insight for this post.'
                    recommendation = parsed.get('recommendation') or self._fallback_recommendation(topic, sentiment)
                    return summary, insight, recommendation, 'live'

                return text_out[:180] or self._fallback_summary(text), 'Gemini insight generated from structured routing.', 'Review the post with human context if needed.', 'live'
            except Exception as exc:
                status = 'quota_exhausted' if '429' in str(exc) or 'RESOURCE_EXHAUSTED' in str(exc) else 'error'
                # Fallback: lightweight local summary when Gemini is not configured or quota is exhausted.
                summary = self._fallback_summary(text)
                insight = self._fallback_insight(language, sentiment, topic, text)
                recommendation = self._fallback_recommendation(topic, sentiment)
                return summary, insight, recommendation, status

        # Fallback: lightweight local summary when Gemini is not configured.
        summary = self._fallback_summary(text)
        insight = self._fallback_insight(language, sentiment, topic, text)
        recommendation = self._fallback_recommendation(topic, sentiment)
        return summary, insight, recommendation, 'fallback'

    def _parse_json_response(self, text_out: str) -> dict:
        try:
            import json
            cleaned = text_out.strip()
            if cleaned.startswith('```'):
                cleaned = cleaned.strip('`')
                if 'json' in cleaned.lower():
                    cleaned = cleaned.split('json', 1)[1]
            return json.loads(cleaned)
        except Exception:
            return {}

    def _fallback_summary(self, text: str) -> str:
        cleaned = re.sub(r'\s+', ' ', text).strip()
        if len(cleaned) <= 100:
            return f'The post discusses {cleaned}, highlighting the main public reaction and context behind the message.'
        return cleaned[:140] + '...'

    def _fallback_insight(self, language: str, sentiment: str, topic: str, text: str) -> str:
        return (
            f'The post reads as {language} content with a {sentiment} tone centered on {topic}. '
            'This suggests a meaningful audience reaction that benefits from contextual review and follow-up.'
        )

    def _fallback_recommendation(self, topic: str, sentiment: str) -> str:
        if sentiment == 'negative':
            return 'Prioritize a human review and prepare a response plan for this sensitive discussion.'
        return f'Continue monitoring this {topic} conversation and capture audience feedback for future improvements.'


def generate_gemini_output(text: str, language: str, sentiment: str, topic: str) -> dict:
    service = GeminiService()
    summary, insight, recommendations, status = service.generate(text, language, sentiment, topic)
    return {
        'summary': summary,
        'insight': insight,
        'recommendations': recommendations,
        'gemini_enabled': service.enabled,
        'gemini_status': status,
    }

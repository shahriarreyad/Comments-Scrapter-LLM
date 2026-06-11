from gemini_service import generate_gemini_output
from local_llm_service import generate_local_llm_output


def generate_ai_output(text: str, language: str, sentiment: str, topic: str, context: dict) -> dict:
    local = generate_local_llm_output(text, context)
    if local and local.get('status') == 'live':
        return {
            'summary': local['summary'],
            'insight': local['insight'],
            'recommendations': local['recommendations'],
            'llm_provider': local['provider'],
            'model': local['model'],
            'llm_status': 'Sent To Local LLM Successfully',
            'local_llm_enabled': True,
            'local_llm_status': local['status'],
            'gemini_enabled': False,
            'gemini_status': 'not_used',
        }

    gemini = generate_gemini_output(text, language, sentiment, topic)
    status = gemini.get('gemini_status')
    live = status == 'live'
    return {
        'summary': gemini['summary'],
        'insight': gemini['insight'],
        'recommendations': gemini['recommendations'],
        'llm_provider': 'Gemini' if live else 'Local Fallback',
        'model': 'Gemini 2.5 Flash' if live else 'Rule-based Intelligence',
        'llm_status': 'Sent To Gemini Successfully' if live else 'LLM Fallback Used',
        'local_llm_enabled': bool(local and local.get('local_llm_enabled')),
        'local_llm_status': (local or {}).get('status', 'not_configured'),
        'gemini_enabled': gemini.get('gemini_enabled', False),
        'gemini_status': status,
    }

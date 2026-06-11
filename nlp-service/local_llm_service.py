import json
import os
import urllib.request


class LocalLLMService:
    def __init__(self):
        self.model = os.getenv('LOCAL_LLM_MODEL', os.getenv('OLLAMA_MODEL', 'qwen2.5:7b'))
        base_url = os.getenv('LOCAL_LLM_URL') or os.getenv('OLLAMA_HOST')
        if base_url:
            self.url = base_url.rstrip('/')
            if not self.url.endswith('/api/generate'):
                self.url = self.url + '/api/generate'
        else:
            self.url = ''
        self.enabled = bool(self.url)

    def generate(self, text: str, context: dict):
        if not self.enabled:
            return None

        prompt = (
            'You are a social media intelligence analyst. Return compact JSON only with '
            'summary, insight, and recommendation.\n\n'
            f'Text: {text}\n'
            f'Context: {json.dumps(context, ensure_ascii=False)}'
        )
        payload = json.dumps({
            'model': self.model,
            'prompt': prompt,
            'stream': False,
            'options': {'temperature': 0.2},
        }).encode('utf-8')
        request = urllib.request.Request(
            self.url,
            data=payload,
            headers={'Content-Type': 'application/json'},
            method='POST',
        )

        try:
            with urllib.request.urlopen(request, timeout=20) as response:
                raw = response.read().decode('utf-8')
            data = json.loads(raw)
            text_out = data.get('response') or ''
            parsed = self._parse_json(text_out)
            if parsed:
                return {
                    'summary': parsed.get('summary') or text[:140],
                    'insight': parsed.get('insight') or 'Local LLM generated a contextual insight.',
                    'recommendations': parsed.get('recommendation') or parsed.get('recommendations') or 'Review and monitor this discussion.',
                    'provider': 'Local LLM',
                    'model': self.model,
                    'status': 'live',
                    'local_llm_enabled': True,
                }
            return {
                'summary': text_out[:180] or text[:140],
                'insight': 'Local LLM generated a contextual insight.',
                'recommendations': 'Review and monitor this discussion.',
                'provider': 'Local LLM',
                'model': self.model,
                'status': 'live',
                'local_llm_enabled': True,
            }
        except Exception as exc:
            return {
                'summary': text[:140],
                'insight': 'Local LLM endpoint was configured but did not return a usable response.',
                'recommendations': 'Check the local model server and retry the analysis.',
                'provider': 'Local LLM',
                'model': self.model,
                'status': f'error: {exc}',
                'local_llm_enabled': True,
            }

    def _parse_json(self, text_out: str) -> dict:
        try:
            cleaned = (text_out or '').strip()
            if cleaned.startswith('```'):
                cleaned = cleaned.strip('`')
                if cleaned.lower().startswith('json'):
                    cleaned = cleaned[4:].strip()
            start = cleaned.find('{')
            end = cleaned.rfind('}')
            if start >= 0 and end > start:
                cleaned = cleaned[start:end + 1]
            return json.loads(cleaned)
        except Exception:
            return {}


def generate_local_llm_output(text: str, context: dict) -> dict | None:
    return LocalLLMService().generate(text, context)

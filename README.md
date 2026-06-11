# Comments Scraper LLM

Hybrid NLP and AI routing project for analyzing social media posts, comments, sentiment, risk, urgency, complaint categories, trends, and entity intelligence.

## Project Structure

- `nlp-service/` - FastAPI backend and NLP intelligence pipeline.
- `frontend/` - React and Vite dashboard.

## Backend

```powershell
cd nlp-service
python -m venv ..\.venv
..\.venv\Scripts\pip install -r requirements.txt
..\.venv\Scripts\python -m uvicorn app:app --host 127.0.0.1 --port 8000
```

Optional environment variables:

- `GOOGLE_API_KEY` enables Gemini fallback.
- `LOCAL_LLM_URL` or `OLLAMA_HOST` enables a local Ollama-compatible LLM endpoint.
- `LOCAL_LLM_MODEL` or `OLLAMA_MODEL` selects the local model name.

The FastText `lid.176.bin` language model is optional and is not committed because it is a large binary file. If you want to use it, place it at `nlp-service/models/lid.176.bin`.

## Frontend

```powershell
cd frontend
npm install
npm run dev -- --host 127.0.0.1 --port 5173
```

Open `http://127.0.0.1:5173` while the backend is running on `http://127.0.0.1:8000`.


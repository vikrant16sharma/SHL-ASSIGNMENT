# SHL Assessment Recommendation Agent

This project is a FastAPI-based conversational assistant for recommending SHL assessments from a local catalog.

## Features

- Recommend an appropriate SHL assessment based on user goals
- Handle off-topic or vague requests gracefully
- Support stateless chat-style requests via a JSON API
- Optionally generate explanations with Gemini when an API key is configured

## Tech Stack

- Python 3.13
- FastAPI
- Uvicorn
- Pydantic
- pytest
- Google Generative AI

## Local Setup

1. Create a `.env` file from `.env.example`
2. Install dependencies:
   ```bash
   python -m pip install -r requirements.txt
   ```
3. Run the app:
   ```bash
   uvicorn main:app --host 0.0.0.0 --port 8000 --reload
   ```

## API Example

```bash
curl -X POST http://127.0.0.1:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"messages":[{"role":"user","content":"Recommend an SHL assessment for sales skills"}]}'
```

## Deployment

The project includes deployment files for Docker and Render. See [DEPLOYMENT.md](DEPLOYMENT.md) for details.

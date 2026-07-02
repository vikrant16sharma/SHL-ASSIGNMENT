# Deployment Guide

## Prerequisites

- Python 3.13 installed
- `GEMINI_API_KEY` available for real Gemini responses
- Docker installed if using container deployment

## Local Deployment

1. Create a `.env` file from `.env.example`:

```bash
copy .env.example .env
```

2. Set your Gemini API key in `.env`:

```ini
GEMINI_API_KEY=your_real_key_here
```

3. Install dependencies:

```bash
python -m pip install -r requirements.txt
```

4. Run locally with Uvicorn:

```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

5. Test the API:

```bash
curl -X POST http://127.0.0.1:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"messages":[{"role":"user","content":"Recommend an SHL assessment for sales skills"}]}'
```

## Docker Deployment

1. Build the image:

```bash
docker build -t shl-recommender .
```

2. Run the container:

```bash
docker run -p 8000:8000 --env-file .env shl-recommender
```

3. Verify the service:

```bash
curl http://127.0.0.1:8000/health
```

## Render Deployment

1. Create a new Web Service on Render.
2. Connect the GitHub repository: https://github.com/vikrant16sharma/SHL-ASSIGNMENT.git
3. Render will read [render.yaml](render.yaml).
4. Set the following environment variables in Render:
   - `GEMINI_API_KEY`
   - `GEMINI_MODEL_NAME=models/gemini-2.5-flash`
5. Deploy the service.

The service will start with:

```bash
uvicorn main:app --host 0.0.0.0 --port $PORT
```

## Production Considerations

- Use a process manager like `gunicorn` or run Uvicorn behind a reverse proxy.
- Store secrets securely, e.g. environment variables in your hosting platform.
- Use HTTPS for public deployment.
- Monitor logs and response errors.

## Notes

- If `GEMINI_API_KEY` is not configured, the service still works but returns fallback explanation text.
- The API contract is stateless: requests must include the full `messages` array.

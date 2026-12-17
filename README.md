# FastAPI Pilot

Small FastAPI pilot with Bearer token auth, tests, and Docker.

## Endpoints

- `GET /health` — public health check
- `POST /items` — create an item (auth required)
- `GET /items` — list items (auth required)
- `GET /items/{item_id}` — get one item (auth required)
- `GET /docs` — OpenAPI / Swagger UI

Items are stored in memory only. Restarting the server clears them.

## Run locally

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Then open http://127.0.0.1:8000/docs

## Run with Docker

```bash
docker build -t fastapi-pilot .
docker run --rm -p 8000:8000 fastapi-pilot
```

## Auth

`/items` endpoints require a Bearer token.

Pilot default token: `pilot-token`

Override it with an environment variable:

```bash
FASTAPI_PILOT_TOKEN=change-me uvicorn app.main:app --reload
```

Do not use the pilot default token in a real deployment.

## curl examples

```bash
curl http://127.0.0.1:8000/health

curl -X POST http://127.0.0.1:8000/items \
  -H "Authorization: Bearer pilot-token" \
  -H "Content-Type: application/json" \
  -d '{"name":"coffee","description":"latte","price":550}'

curl http://127.0.0.1:8000/items \
  -H "Authorization: Bearer pilot-token"
```

## Tests

```bash
pytest -q
```

## Project structure

```text
app/
  main.py        FastAPI app, auth, in-memory store
tests/
  test_api.py    API tests
Dockerfile
requirements.txt
```

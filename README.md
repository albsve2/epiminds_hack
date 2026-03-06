# Waddle (multi agentic marketing app)

Waddle is a campaign idea generator powered by multiple AI personas.
You give it a product or campaign brief, and it returns a synthesized output you can use as a creative starting point.

The project includes:
- A FastAPI backend (`api.py`)
- A React + Vite frontend (`frontend/`)
- A multi-agent orchestration flow (details in `architecture.md`)

## Architecture

For technical design and internals, see `architecture.md`.

## Quick Start (Local)

### 1. Prerequisites

- Python 3.11+
- Node.js 18+
- Anthropic API key

### 2. Environment

Copy `.env.example` to `.env` and set your key:

```bash
cp .env.example .env
```

Required variable:

```bash
ANTHROPIC_API_KEY=your_key_here
```

### 3. Install Dependencies

Backend:

```bash
pip install -r requirements.txt
```

Frontend:

```bash
cd frontend && npm install
```

### 4. Run Backend

From project root:

```bash
uvicorn api:app --host 0.0.0.0 --port 8000
```

Backend URL: `http://localhost:8000`

### 5. Run Frontend

In another terminal:

```bash
cd frontend && npm run dev -- --host 0.0.0.0 --port 5173
```

Frontend URL: `http://localhost:5173`

If your backend is not running on `http://localhost:8000`, set `VITE_API_BASE_URL` before starting frontend.

Example:

```bash
cd frontend && VITE_API_BASE_URL=http://localhost:9000 npm run dev
```

## Run With Docker

Build image:

```bash
docker build -t multi-agentic-marketing -f dockerfile .
```

Run container (API + frontend dev server):

```bash
docker run --rm -p 8000:8000 -p 5173:5173 --env-file .env multi-agentic-marketing
```

## API Overview

### `GET /health`

Simple health check.

```bash
curl http://localhost:8000/health
```

### `POST /run`

Starts one campaign analysis run.

Minimal request:

```bash
curl -X POST http://localhost:8000/run \
	-H "Content-Type: application/json" \
	-d '{
		"product_description": "A music streaming app used by young adults in Sweden where many stay on free tier instead of paying for premium"
	}'
```

Request with timeout and selected sections:

```bash
curl -X POST http://localhost:8000/run \
	-H "Content-Type: application/json" \
	-d '{
		"product_description": "A D2C snack brand launching sugar-free protein bars for students",
		"timeout_seconds": 240,
		"sections": ["cultural", "video_script", "contradiction", "synthesizer"]
	}'
```

Response always includes:
- `product_description`
- `synthesis`

Optional response controls:
- `include_sections: true` returns all generated sections
- `sections: [ ... ]` returns only specific sections

### `GET /run-status`

Returns live run progress used by the frontend loader.

```bash
curl http://localhost:8000/run-status
```

## Agent Toggle

You can disable one or more agents at runtime with `SWARM_DISABLED_AGENTS`.

Current default:

```bash
SWARM_DISABLED_AGENTS=linguist
```

Examples:

```bash
# Re-enable all agents
SWARM_DISABLED_AGENTS="" uvicorn api:app --host 0.0.0.0 --port 8000

# Disable a custom set
SWARM_DISABLED_AGENTS="linguist,meta" uvicorn api:app --host 0.0.0.0 --port 8000
```

## Project Pointers

- `api.py`: FastAPI routes (`/health`, `/run`, `/run-status`)
- `main.py`: run orchestration entrypoint
- `shared_whiteboard.py`: shared run state and section helpers
- `agents/`: individual agent logic
- `frontend/`: React application

## Notes

- Each run uses a temporary copy of `core/shared_whiteboard.md` so the template remains unchanged.
- If a run takes too long, increase `timeout_seconds` in your `/run` request.

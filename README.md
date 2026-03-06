# epiminds_hack

## FastAPI

Start the API server:

```bash
uvicorn api:app --host 0.0.0.0 --port 8000
```

Health check:

```bash
curl http://localhost:8000/health
```

Run product-description analysis:

```bash
curl -X POST http://localhost:8000/run \
	-H "Content-Type: application/json" \
	-d '{
		"product_description": "A music streaming app used by young adults in Sweden where many stay on free tier instead of paying for premium",
		"timeout_seconds": 240,
		"sections": ["cultural", "contradiction", "synthesizer"]
	}'
```

The `POST /run` response always includes `product_description` and `synthesis`.

- Set `include_sections=true` to return all section content generated during that run.
- Set `sections` to return only specific sections (for example: `"sections": ["cultural", "synthesizer"]`).

Runs now use a temporary copy of `core/shared_whiteboard.md`, so the template file stays unchanged across executions.

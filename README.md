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

Run a campaign:

```bash
curl -X POST http://localhost:8000/run \
	-H "Content-Type: application/json" \
	-d '{
		"campaign": {
			"brand": "Spotify Sverige",
			"problem": "Unga 18-25 anvander Spotify men betalar inte for Premium",
			"current_approach": "3 manader gratis, sen 119 kr/man",
			"goal": "Konvertera gratis-anvandare till betalande",
			"channels": "TikTok, Instagram"
		},
		"timeout_seconds": 240,
		"include_sections": true
	}'
```

The `POST /run` response always includes `campaign` and `synthesis`. Set `include_sections=true` to also return raw section content from `core/shared_whiteboard.md`.

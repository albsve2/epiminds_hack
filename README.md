# epiminds_hack

## Setup

1. Install dependencies:
	```bash
	pip install -r requirements.txt
	```
2. Configure your Groq key:
	```bash
	cp .env.example .env
	```
	Then set `GROQ_API_KEY` in `.env`.
3. Run:
	```bash
	python main.py
	```

## Model

The project uses Groq with model `llama-3.3-70b-versatile`.
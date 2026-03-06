import json
from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()
client = Anthropic()

def call_claude(system, user, max_tokens=1200, parse_json=True):
    resp = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=max_tokens,
        system=system,
        messages=[{"role": "user", "content": user}]
    )
    text = resp.content[0].text.strip()
    if text.startswith("```"):
        text = text.split("```")[1]
        if text.startswith("json"):
            text = text[4:]

    cleaned = text.strip()
    if not parse_json:
        return cleaned

    result = json.loads(cleaned)
    if isinstance(result, list):
        result = result[0]
    return result

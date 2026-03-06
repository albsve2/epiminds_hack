import json
from groq import Groq
from dotenv import load_dotenv

load_dotenv()
client = Groq()

MODEL = "llama-3.3-70b-versatile"


def call_groq(system, user):
    resp = client.chat.completions.create(
        model=MODEL,
        temperature=0.2,
        max_tokens=1200,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
    )

    text = (resp.choices[0].message.content or "").strip()

    if text.startswith("```"):
        text = text.split("```", 2)[1]
        if text.startswith("json"):
            text = text[4:]

    result = json.loads(text.strip())
    if isinstance(result, list):
        result = result[0]
    return result

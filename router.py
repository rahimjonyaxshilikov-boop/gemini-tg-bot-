import httpx
from google import genai
from config import (
    GEMINI_API_KEY,
    GEMINI_MODEL,
    GROQ_API_KEY,
    GROQ_MODEL,
    OPENROUTER_API_KEY,
    OPENROUTER_MODEL,
)


def provider_status() -> dict[str, bool]:
    return {
        "gemini": bool(GEMINI_API_KEY),
        "groq": bool(GROQ_API_KEY),
        "openrouter": bool(OPENROUTER_API_KEY),
    }


async def generate_reply(messages: list[dict]) -> tuple[str, str]:
    errors: list[str] = []

    if GEMINI_API_KEY:
        try:
            client = genai.Client(api_key=GEMINI_API_KEY)
            contents = [
                {
                    "role": "model" if m["role"] == "assistant" else "user",
                    "parts": [{"text": m["content"]}],
                }
                for m in messages
            ]
            res = client.models.generate_content(model=GEMINI_MODEL, contents=contents)
            if res.text:
                return res.text.strip(), f"gemini:{GEMINI_MODEL}"
        except Exception as e:
            errors.append(f"gemini: {e}")

    if GROQ_API_KEY:
        try:
            async with httpx.AsyncClient(timeout=60) as client:
                r = await client.post(
                    "https://api.groq.com/openai/v1/chat/completions",
                    headers={"Authorization": f"Bearer {GROQ_API_KEY}"},
                    json={"model": GROQ_MODEL, "messages": messages},
                )
                r.raise_for_status()
                return r.json()["choices"][0]["message"]["content"].strip(), f"groq:{GROQ_MODEL}"
        except Exception as e:
            errors.append(f"groq: {e}")

    if OPENROUTER_API_KEY:
        try:
            async with httpx.AsyncClient(timeout=60) as client:
                r = await client.post(
                    "https://openrouter.ai/api/v1/chat/completions",
                    headers={
                        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
                        "X-Title": "Omni Personal Bot",
                    },
                    json={"model": OPENROUTER_MODEL, "messages": messages},
                )
                r.raise_for_status()
                return (
                    r.json()["choices"][0]["message"]["content"].strip(),
                    f"openrouter:{OPENROUTER_MODEL}",
                )
        except Exception as e:
            errors.append(f"openrouter: {e}")

    raise RuntimeError("Barcha provayderlar ishlamadi: " + " | ".join(errors))

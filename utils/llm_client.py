import os
import logging
from openai import OpenAI

logger = logging.getLogger("detective.llm_client")

DEFAULT_MODEL = "gemini-2.5-flash"
_client = None


def get_client():
    global _client
    if _client is None:
        _client = OpenAI(
            api_key=os.environ.get("GEMINI_API_KEY"),
            base_url="https://generativelanguage.googleapis.com/v1beta/openai"
        )
    return _client


def call_llm(user=None, system=None, messages=None, model=DEFAULT_MODEL, max_tokens=1024):
    try:
        client = get_client()
        if messages is not None:
            full_messages = ([{"role": "system", "content": system}] if system else []) + messages
        else:
            if user is None:
                raise ValueError("Either 'user' or 'messages' must be provided.")
            full_messages = ([{"role": "system", "content": system}] if system else []) + [{"role": "user", "content": user}]
        response = client.chat.completions.create(model=model, messages=full_messages, max_tokens=max_tokens, temperature=0.4)
        text = response.choices[0].message.content.strip()
        tokens = getattr(response.usage, "total_tokens", 0) if response.usage else 0
        return {"text": text, "tokens": tokens}
    except Exception as e:
        logger.error(f"LLM call failed: {e}")
        return {"text": "[LLM_ERROR: No response]", "tokens": 0}
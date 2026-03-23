"""
LLM client — Cerebras only (llama3.1-8b or qwen-3-235b-instruct).
Includes rate limiting and retry on 429.
"""
import time
import threading
import requests
from research_agent import config

# Thread-safe rate limiter
_lock = threading.Lock()
_last_call_time = 0.0
_min_interval = 60.0 / config.CEREBRAS_RPM  # seconds between calls


def call_llm(prompt: str, max_tokens: int = 1024) -> str:
    """Call Cerebras with rate limiting and 429 retry."""
    _wait_for_rate_limit()
    return _call_cerebras(prompt, max_tokens)


def _wait_for_rate_limit():
    """Enforce minimum interval between Cerebras calls."""
    global _last_call_time
    with _lock:
        now = time.time()
        elapsed = now - _last_call_time
        if elapsed < _min_interval:
            time.sleep(_min_interval - elapsed)
        _last_call_time = time.time()


def _call_cerebras(prompt: str, max_tokens: int, retries: int = 4) -> str:
    backoff = 5.0
    for attempt in range(retries):
        try:
            resp = requests.post(
                "https://api.cerebras.ai/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {config.CEREBRAS_API_KEY}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": config.CEREBRAS_MODEL,
                    "messages": [{"role": "user", "content": prompt}],
                    "max_tokens": max_tokens,
                },
                timeout=60,
            )
            if resp.status_code == 429:
                retry_after = float(resp.headers.get("Retry-After", backoff))
                print(f"[LLM] Rate limited (429). Waiting {retry_after:.1f}s...")
                time.sleep(retry_after)
                backoff *= 2
                continue
            resp.raise_for_status()
            return resp.json()["choices"][0]["message"]["content"]
        except requests.RequestException as e:
            if attempt == retries - 1:
                raise
            print(f"[LLM] Request failed (attempt {attempt+1}): {e}. Retrying in {backoff}s...")
            time.sleep(backoff)
            backoff *= 2
    raise RuntimeError("Cerebras LLM call failed after all retries.")

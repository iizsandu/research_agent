from abc import ABC
from typing import List
import time
import requests

from research_agent.models import Paper


class BaseSourceAdapter(ABC):
    """Base adapter with retry logic and 429 rate-limit handling."""

    # Subclasses can override to add a delay between requests
    request_delay: float = 0.0

    def search(self, query: str, max_results: int = 10) -> List[Paper]:
        raise NotImplementedError

    def _get_with_retry(
        self,
        url: str,
        params: dict = None,
        headers: dict = None,
        retries: int = 3,
        backoff: float = 2.0,
    ) -> requests.Response:
        if self.request_delay > 0:
            time.sleep(self.request_delay)

        attempt = 0
        while attempt < retries:
            try:
                resp = requests.get(url, params=params, headers=headers, timeout=15)

                if resp.status_code == 429:
                    attempt += 1
                    if attempt >= retries:
                        resp.raise_for_status()
                    wait = float(resp.headers.get("Retry-After", backoff * attempt))
                    print(f"[{self.__class__.__name__}] Rate limited (429). Waiting {wait:.1f}s... (attempt {attempt}/{retries})")
                    time.sleep(wait)
                    continue

                if resp.status_code >= 500:
                    # Server-side error — no point retrying immediately, skip gracefully
                    print(f"[{self.__class__.__name__}] Server error ({resp.status_code}), skipping.")
                    raise requests.HTTPError(f"{resp.status_code} Server Error", response=resp)

                resp.raise_for_status()
                return resp

            except requests.RequestException as e:
                attempt += 1
                if attempt >= retries:
                    raise
                wait = backoff ** attempt
                print(f"[{self.__class__.__name__}] Attempt {attempt} failed: {e}. Retrying in {wait:.1f}s...")
                time.sleep(wait)

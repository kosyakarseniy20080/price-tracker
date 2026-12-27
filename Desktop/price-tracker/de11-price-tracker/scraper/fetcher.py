import time
from pathlib import Path

import httpx

from config import Settings


class Fetcher:
    def __init__(self, settings: Settings):
        self.s = settings
        self.client = httpx.Client(
            timeout=15.0,
            follow_redirects=True,
            headers={"User-Agent": "de11-price-tracker/1.0"},
        )
        self.raw = Path(settings.raw_dir)
        self.raw.mkdir(parents=True, exist_ok=True)
        self._last_req = 0.0

    def _throttle(self) -> None:
        elapsed = time.time() - self._last_req
        if elapsed < self.s.delay:
            time.sleep(self.s.delay - elapsed)
        self._last_req = time.time()

    def fetch(self, url: str, save_as: str | None = None) -> str:
        last_exc: Exception | None = None
        for attempt in range(self.s.max_retries + 1):
            self._throttle()
            try:
                r = self.client.get(url)
                r.raise_for_status()
                html = r.text
                if save_as:
                    path = self.raw / save_as
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_text(html, encoding="utf-8")
                return html
            except (httpx.HTTPError, httpx.TimeoutException) as exc:
                last_exc = exc
                if attempt == self.s.max_retries:
                    break
                time.sleep(self.s.backoff_base * (2 ** attempt))
        raise RuntimeError(f"Failed to fetch {url}: {last_exc}")

    def close(self) -> None:
        self.client.close()
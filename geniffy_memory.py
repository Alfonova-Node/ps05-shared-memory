"""Thin Geniffy REST client shared by both demo agents.

Every memory operation in the demo goes through this file, so it is the
single, easy-to-audit place where Geniffy is used.
"""

import json
import os
import time
import urllib.error
import urllib.request

DEFAULT_BASE = "https://api.geniffy.com/v1"


class GeniffyError(RuntimeError):
    """Raised when Geniffy returns an error or cannot be reached."""


class GeniffyMemory:
    def __init__(self, api_key=None, space=None, base=None):
        self.api_key = api_key or os.environ.get("GENIFFY_API_KEY")
        if not self.api_key:
            raise GeniffyError("GENIFFY_API_KEY is not set (copy .env.example to .env)")
        self.space = space or os.environ.get("GENIFFY_SPACE", "ps05_demo")
        self.base = (base or os.environ.get("GENIFFY_BASE_URL") or DEFAULT_BASE).rstrip("/")

    def _call(self, method, path, body=None, timeout=45):
        url = f"{self.base}{path}"
        data = json.dumps(body).encode() if body is not None else None
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "X-Geniffy-Space": self.space,
        }
        if data is not None:
            headers["Content-Type"] = "application/json"
        req = urllib.request.Request(url, data=data, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                raw = resp.read()
                return json.loads(raw) if raw else {}
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", "replace")
            raise GeniffyError(
                f"Geniffy {method} {path} failed: HTTP {exc.code}: {detail[:300]}"
            ) from exc
        except urllib.error.URLError as exc:
            raise GeniffyError(f"Geniffy network error: {exc}") from exc

    def remember(self, text):
        """Save a durable note (a failed attempt, a fix, a handoff)."""
        return self._call("POST", "/memories", {"text": text})

    def briefing(self, cue):
        """Get the short, cue-relevant memory an agent should read before acting."""
        data = self._call("POST", "/briefing", {"cue": cue})
        return data.get("briefing", "") or ""

    def context(self, question):
        """Ask for the raw context behind a question."""
        data = self._call("POST", "/context", {"question": question})
        return data.get("context", "") or data.get("answer", "") or ""

    def wait_until_recalled(self, needle, question, timeout=90, interval=3):
        """Poll until a just-saved fact is visible to the retrieval layer."""
        deadline = time.time() + timeout
        text = ""
        while time.time() < deadline:
            text = self.context(question)
            if needle.lower() in text.lower():
                return text
            time.sleep(interval)
        return text

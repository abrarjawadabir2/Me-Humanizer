#!/usr/bin/env python3
"""Refresh source fingerprints, never executing or importing remote text."""
import datetime
import hashlib
import json
from pathlib import Path
import urllib.request

SOURCES = {
    "Wikipedia: Signs of AI writing": "https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing",
    "GOV.UK: Tone": "https://guidance.publishing.service.gov.uk/writing-to-gov-uk-standards/writing-guidelines/right-tone/",
    "Digital.gov: Plain language": "https://digital.gov/guides/plain-language",
}
MAX_BYTES = 8 * 1024 * 1024

def snapshot():
    rows = []
    for name, url in SOURCES.items():
        request = urllib.request.Request(url, headers={"User-Agent": "MeHumanizer/0.1 (source monitoring; https://github.com/abrarjawadabir2/me-humanizer)"})
        with urllib.request.urlopen(request, timeout=30) as response:
            if response.status != 200:
                raise RuntimeError(f"{name}: HTTP {response.status}")
            raw = response.read(MAX_BYTES + 1)
            if len(raw) > MAX_BYTES:
                raise RuntimeError(f"{name}: source too large")
            rows.append({"name": name, "url": url, "resolved_url": response.url,
                         "sha256": hashlib.sha256(raw).hexdigest(),
                         "last_modified": response.headers.get("Last-Modified")})
    return {"checked_at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), "sources": rows}

if __name__ == "__main__":
    target = Path(__file__).resolve().parents[1] / "references/source-status.json"
    data = snapshot()
    temporary = target.with_suffix(".tmp")
    temporary.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    temporary.replace(target)

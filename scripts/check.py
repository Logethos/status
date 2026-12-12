"""Check each Logethos service and write site/status.json. Exit code is always 0; the workflow
reads `down` from the JSON to open or close incidents."""

import json
import time
from concurrent.futures import ThreadPoolExecutor
import urllib.request
from datetime import datetime, timezone

SERVICES = [
    {"id": "website", "name": "Website (logethos.com)", "url": "https://logethos.com/", "expect": "Logethos"},
    {"id": "accounts", "name": "Sign-in and billing (accounts.logethos.com)", "url": "https://accounts.logethos.com/login", "expect": None},
    {"id": "evigate-app", "name": "Evigate app", "url": "https://evigate.logethos.com/", "expect": None},
    {"id": "evigate-api", "name": "Evigate API", "url": "https://api.evigate.logethos.com/health", "expect": '"ok"'},
    {"id": "auditly-app", "name": "Auditly app", "url": "https://auditly.logethos.com/", "expect": None},
    {"id": "auditly-api", "name": "Auditly API", "url": "https://api.auditly.logethos.com/health", "expect": '"ok"'},
]


def probe(svc):
    started = time.time()
    for attempt in range(2):  # one retry, so a single dropped packet isn't an incident
        try:
            req = urllib.request.Request(svc["url"], headers={"User-Agent": "logethos-status/1"})
            with urllib.request.urlopen(req, timeout=10) as r:
                body = r.read(200_000).decode("utf-8", "ignore")
                ok = 200 <= r.status < 400 and (svc["expect"] is None or svc["expect"] in body)
                if ok:
                    return {"up": True, "ms": int((time.time() - started) * 1000)}
                err = f"HTTP {r.status}" if not (200 <= r.status < 400) else "unexpected response"
        except Exception as e:  # noqa: BLE001
            err = type(e).__name__
        time.sleep(5)
    return {"up": False, "ms": None, "error": err}


def main():
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with ThreadPoolExecutor(len(SERVICES)) as pool:  # in parallel: a run takes seconds, not minutes
        results = [{"id": s["id"], "name": s["name"], **r} for s, r in zip(SERVICES, pool.map(probe, SERVICES))]
    out = {"checked_at": now, "services": results, "down": [r["id"] for r in results if not r["up"]]}
    with open("site/status.json", "w") as f:
        json.dump(out, f, indent=2)
    print(json.dumps(out))


if __name__ == "__main__":
    main()

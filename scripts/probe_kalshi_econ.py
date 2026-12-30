"""List open Kalshi events for every configured series (read-only diagnostic)."""
import json
import re
import time
import urllib.request
from pathlib import Path

BASE = "https://api.elections.kalshi.com/trade-api/v2"
CONFIG = Path(__file__).resolve().parents[1] / "config" / "kalshi-series.json"


def get(path):
    for attempt in range(4):
        try:
            req = urllib.request.Request(BASE + path, headers={"User-Agent": "econ-dashboard-probe/1.0"})
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception:
            if attempt == 3:
                raise
            time.sleep(3 * (attempt + 1))


def show(series):
    try:
        markets = get(f"/markets?series_ticker={series}&status=open&limit=1000").get("markets", [])
    except Exception as exc:
        print(f"{series}: error {exc}")
        return
    events = {}
    for m in markets:
        events.setdefault(m.get("event_ticker"), []).append(m)
    print(f"{series}: {len(events)} open event(s)")
    for ev, ms in sorted(events.items(), key=lambda kv: min(m.get("close_time") or "9" for m in kv[1])):
        priced = sum(1 for m in ms if float(m.get("last_price_dollars") or 0) > 0)
        sample = [(m.get("yes_sub_title"), m.get("last_price_dollars"), m.get("yes_bid_dollars"), m.get("yes_ask_dollars")) for m in ms[:8]]
        print(f"  {ev} close={min(m.get('close_time') or '' for m in ms)} n={len(ms)} traded={priced} title={ms[0].get('title')!r} {sample}")


def main():
    configured = [s["series"] for s in json.loads(CONFIG.read_text(encoding="utf-8"))]
    for s in configured:
        show(s)
        time.sleep(1)
    print("== related series ==")
    rows = get("/series").get("series") or []
    print("series total", len(rows))
    pat = re.compile(r"korea|kospi|mortgage|soft landing|state of the economy|economic path|stagflation", re.I)
    for r in rows:
        if r.get("ticker") not in configured and pat.search((r.get("title") or "") + " " + (r.get("ticker") or "")):
            print("RELATED", r.get("title"), r.get("category"))
            show(r["ticker"])
            time.sleep(1)


if __name__ == "__main__":
    main()

"""Probe Kalshi public API for economics series tickers (read-only diagnostic)."""
import json
import urllib.request

BASE = "https://api.elections.kalshi.com/trade-api/v2"


def get(path):
    req = urllib.request.Request(BASE + path, headers={"User-Agent": "econ-dashboard-probe/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def econ_series():
    out, cursor = [], ""
    for _ in range(20):
        q = "/series?category=Economics&limit=200" + (f"&cursor={cursor}" if cursor else "")
        d = get(q)
        out.extend(d.get("series", []))
        cursor = d.get("cursor") or ""
        if not cursor:
            break
    return out


def main():
    try:
        rows = econ_series()
        print(f"ECON SERIES: {len(rows)}")
        for s in rows:
            print(f"{s.get('ticker')}\t{(s.get('title') or '')[:90]}")
    except Exception as exc:
        print("series list failed:", exc)
    cands = ["KXPCECORE", "KXCOREPCE", "KXPCE", "KXINITCLAIMS", "KXJOBLESSCLAIMS", "KXCLAIMS",
             "KXRETAILSALES", "KXRETAIL", "KXHOUSINGSTARTS", "KXEXISTINGHOMESALES", "KXNEWHOMESALES",
             "KXBUILDINGPERMITS", "KXMORTGAGERATE", "KXAAAGASW", "KXGASPRICE", "KXCONSUMERCONF",
             "KXISM", "KXBOEDECISION", "KXBOJDECISION", "KXECBDECISION", "KXBOCDECISION",
             "KXGDPNOW", "KXECONPATH", "KXCBDECISIONKOREA", "KXHOUSINGINFLATION"]
    for c in cands:
        try:
            d = get(f"/markets?series_ticker={c}&status=open&limit=200")
            mk = d.get("markets", [])
            print(f"CAND {c}: open={len(mk)} sample={[m.get('yes_sub_title') for m in mk[:3]]}")
        except Exception as exc:
            print(f"CAND {c}: error {exc}")


if __name__ == "__main__":
    main()

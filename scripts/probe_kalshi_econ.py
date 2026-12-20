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
    except Exception as exc:
        print("series list failed:", exc)
    cands = ["KXPCECORE", "KXJOBLESSCLAIMS", "KXJOBLESS", "KXRETAIL", "KXHOUSESTART", "KXHOUSINGSTART",
             "KXHOME", "KXNHSALES", "KXEHSHARE", "KXEXUSHOME", "KXUSHOME", "KXMORTGAGERATE", "KX30YMORTW",
             "KXFRM", "KXAAAGASW", "KXDIESEL", "KXDIESELW", "KXOILW", "KXUSMICHCSP", "KXISMSERVICES",
             "KXUSISMSERV", "KXCBDECISIONCANADA", "KXCBDECISIONJAPAN", "KXCBDECISIONENGLAND",
             "KXCBDECISIONMEXICO", "KXCBDECISIONKOREA", "KXBOE", "KXECB", "KXCBDECISIONEU", "KXECBRATE",
             "KXGDPNOM", "KXCPICOREYOY", "KXECONPATH", "KXNBERRECESSQ", "KXRECSSNBER", "KXCPIGAS",
             "KXBUILDPERMS", "KXCBDECISIONECB", "KXCBDECISIONEUROPE", "KXFEDHIKE", "KXUMICHOVR"]
    import time
    for c in cands:
        for attempt in range(4):
            try:
                d = get(f"/markets?series_ticker={c}&status=open&limit=200")
                mk = d.get("markets", [])
                ev = sorted({(m.get("event_ticker") or "") for m in mk})[:3]
                print(f"CAND {c}: open={len(mk)} events={ev} sample={[(m.get('yes_sub_title'), m.get('last_price_dollars')) for m in mk[:4]]}")
                break
            except Exception as exc:
                if attempt == 3:
                    print(f"CAND {c}: error {exc}")
                time.sleep(3 * (attempt + 1))
        time.sleep(1.2)


if __name__ == "__main__":
    main()

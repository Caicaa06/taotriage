#!/usr/bin/env python3
"""TaoTriage — explainable Bittensor subnet health triage for new builders.

Reads the free, keyless, read-only Taoswap public API
(https://api.taoswap.org/v2/subnets/). No wallet, no API key, no signing,
no transactions. Pure Python standard library.

The score is a triage aid, not financial advice: every point is itemised
so a builder (or an AI agent) can see *why* a subnet ranked where it did
and which red flags fired.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import math
import sys
import urllib.request

API_URL = "https://api.taoswap.org/v2/subnets/"


def _num(v, default=0.0):
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else default


def _log_score(value, ceiling, points):
    """Log-scale score: 0 at value<=0, `points` at value>=ceiling."""
    if value <= 0:
        return 0.0
    return points * min(1.0, math.log10(1 + value) / math.log10(1 + ceiling))


def score_subnet(s: dict) -> dict:
    """Return an itemised health score (0-100) plus red flags for one subnet."""
    parts = {}

    # Emission share of the network (log scale; top subnets reach ~13%).
    parts["emission"] = _log_score(_num(s.get("emission_percent")), 5.0, 20)
    # Miner burn: 100% burned means miners earn nothing -> 0 points.
    burn = min(100.0, max(0.0, _num(s.get("emission_miner_burn"))))
    parts["miner_burn"] = 20 * (1 - burn / 100.0)
    # Active miners (log scale).
    parts["active_miners"] = _log_score(_num(s.get("active_miners")), 200, 15)
    # Decentralisation: inverse top-10 holder share + Nakamoto coefficient.
    top10 = min(1.0, max(0.0, _num(s.get("top10_share"), 1.0)))
    nakamoto = _num(s.get("nakamoto_coefficient"))
    parts["decentralisation"] = 10 * (1 - top10) + 5 * min(1.0, nakamoto / 15.0)
    # Liquidity: USD depth to move price down 2% (log scale).
    parts["liquidity"] = _log_score(_num(s.get("depth_down_2pct_usd")), 100_000, 15)
    # Holder base (log scale).
    parts["holders"] = _log_score(_num(s.get("holders_count")), 5_000, 10)
    # 7-day momentum, capped so a pump cannot dominate the score.
    mom = _num(s.get("price_evolution_d_7"))
    parts["momentum_7d"] = 5 * (0.5 + 0.5 * max(-1.0, min(1.0, mom / 25.0)))

    total = sum(parts.values())

    flags = []
    if not s.get("emission_is_enabled", True):
        flags.append("emission_disabled")
        total = min(total, 20.0)
    if burn >= 90:
        flags.append(f"miner_burn_{burn:.0f}pct")
    if _num(s.get("active_miners")) == 0:
        flags.append("no_active_miners")
    if top10 >= 0.90:
        flags.append(f"top10_holds_{top10*100:.0f}pct")
    if 0 < _num(s.get("depth_down_2pct_usd")) < 1_000:
        flags.append("thin_liquidity_under_$1k")
    dereg = s.get("dereg") or {}
    if isinstance(dereg, dict) and str(dereg.get("risk_level", "")).lower() in ("high", "critical"):
        flags.append(f"dereg_risk_{dereg['risk_level']}")
    if _num(s.get("emission_percent")) == 0:
        flags.append("zero_emission_share")

    total = round(total, 1)
    grade = "A" if total >= 75 else "B" if total >= 60 else "C" if total >= 45 else "D" if total >= 30 else "E"
    return {
        "netuid": s.get("id"),
        "name": s.get("name") or f"Subnet {s.get('id')}",
        "score": round(total, 1),
        "grade": grade,
        "parts": {k: round(v, 1) for k, v in parts.items()},
        "flags": flags,
        "emission_percent": round(_num(s.get("emission_percent")), 4),
        "miner_burn_pct": round(burn, 1),
        "active_miners": int(_num(s.get("active_miners"))),
        "holders": int(_num(s.get("holders_count"))),
        "top10_share_pct": round(top10 * 100, 1),
        "volume_24h_usd": round(_num(s.get("volume_24h_usd")), 0),
        "depth_down_2pct_usd": round(_num(s.get("depth_down_2pct_usd")), 0),
        "price_change_7d_pct": round(mom, 1),
    }


def triage(payload: dict) -> list[dict]:
    rows = [score_subnet(s) for s in payload.get("results", []) if s.get("id") != 0]
    return sorted(rows, key=lambda r: -r["score"])


def fetch(url: str = API_URL) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": "TaoTriage/0.1 (read-only hackathon prototype)"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def render(rows, fmt):
    if fmt == "json":
        return json.dumps(rows, indent=2)
    if fmt == "csv":
        buf = io.StringIO()
        fields = [k for k in rows[0] if k not in ("parts", "flags")] + ["flags"] if rows else []
        w = csv.DictWriter(buf, fieldnames=fields)
        w.writeheader()
        for r in rows:
            w.writerow({**{k: r[k] for k in fields if k != "flags"}, "flags": ";".join(r["flags"])})
        return buf.getvalue()
    if fmt == "markdown":
        lines = ["| NetUID | Subnet | Score | Grade | Emission % | Burn % | Miners | Flags |",
                 "|---:|---|---:|:---:|---:|---:|---:|---|"]
        for r in rows:
            lines.append(f"| {r['netuid']} | {r['name']} | {r['score']} | {r['grade']} | "
                         f"{r['emission_percent']} | {r['miner_burn_pct']} | {r['active_miners']} | "
                         f"{', '.join(r['flags']) or '—'} |")
        return "\n".join(lines)
    lines = [f"{'SN':>4}  {'Subnet':<24} {'Score':>5}  Gr  {'Emis%':>7} {'Burn%':>6} {'Miners':>6}  Flags"]
    for r in rows:
        lines.append(f"{r['netuid']:>4}  {str(r['name'])[:24]:<24} {r['score']:>5}  {r['grade']}   "
                     f"{r['emission_percent']:>7} {r['miner_burn_pct']:>6} {r['active_miners']:>6}  "
                     f"{', '.join(r['flags'])}")
    return "\n".join(lines)


def main(argv=None):
    p = argparse.ArgumentParser(description="TaoTriage: explainable Bittensor subnet health triage (read-only, no wallet/key).")
    p.add_argument("--input", help="Read a saved /v2/subnets/ JSON payload instead of fetching live")
    p.add_argument("--top", type=int, default=20, help="Show top N subnets (default 20, 0 = all)")
    p.add_argument("--min-score", type=float, default=0)
    p.add_argument("--netuid", type=int, help="Show the itemised breakdown for one subnet")
    p.add_argument("--format", choices=["table", "json", "csv", "markdown"], default="table")
    args = p.parse_args(argv)

    payload = json.load(open(args.input)) if args.input else fetch()
    rows = triage(payload)
    if args.netuid is not None:
        rows = [r for r in rows if r["netuid"] == args.netuid]
        if not rows:
            print(f"NetUID {args.netuid} not found", file=sys.stderr)
            return 1
        print(json.dumps(rows[0], indent=2))
        return 0
    rows = [r for r in rows if r["score"] >= args.min_score]
    if args.top:
        rows = rows[: args.top]
    print(render(rows, args.format))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

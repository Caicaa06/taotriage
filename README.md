# TaoTriage — Bittensor Subnet Health Triage for New Builders

**2026 Bittensor Global Hackathon · Track 2: Developer Tools & Infrastructure**
(monitoring & analytics / performance evaluation)

Bittensor has 139 live subnets. A newcomer who wants to mine, validate, or
build on one faces a wall of dashboards and no honest answer to the first
question: *where do I start, and what should I avoid?* TaoTriage triages
every subnet into an explainable 0–100 health score with itemised parts and
explicit red flags — in a zero-dependency CLI (agent-friendly JSON/CSV/
Markdown) and a single-file live web dashboard.

**Read-only by design:** no wallet, no API key, no signing, no transactions,
no TAO required. Data comes from the free public Taoswap API
(`https://api.taoswap.org/v2/subnets/`, CORS-enabled, no key).

> The score is a triage aid, not financial advice. Every point is itemised
> so you can disagree with the weighting and still use the evidence.

## Quick start

```bash
# CLI (Python 3.9+, standard library only — nothing to install)
python3 taotriage.py --top 20                 # ranked table, live data
python3 taotriage.py --netuid 64              # itemised breakdown for one subnet
python3 taotriage.py --format json --top 0    # all subnets, for agents/scripts
python3 taotriage.py --format markdown --min-score 60
python3 taotriage.py --input saved.json       # offline, from a saved API payload

# Web dashboard (single file, fetches live data in the browser)
python3 -m http.server 8000   # then open http://localhost:8000
# …or just open index.html / publish it with GitHub Pages

# Tests
python3 -m unittest -v
```

## How the score works (0–100)

| Component | Points | Signal |
|---|---:|---|
| Emission share | 20 | Share of network emission (log scale) |
| Miner-burn inverse | 20 | 100% burn = miners earn nothing = 0 points |
| Active miners | 15 | Real participation, not just registrations (log) |
| Decentralisation | 15 | Inverse top-10 holder share + Nakamoto coefficient |
| Liquidity depth | 15 | USD depth to move price down 2% (log) |
| Holders | 10 | Size of the holder base (log) |
| 7-day momentum | 5 | Capped, so a pump cannot dominate the score |

**Red flags** fire independently of the score: `emission_disabled`
(score capped at 20), `miner_burn_≥90pct`, `no_active_miners`,
`top10_holds_≥90pct`, `thin_liquidity_under_$1k`, `dereg_risk_high`,
`zero_emission_share`.

Log scales are deliberate: subnet size spans orders of magnitude, and a
linear score would just re-rank subnets by emission. Momentum is capped
at 5 points so TaoTriage rewards durable health, not this week's pump.

## Example (live, 17 Dec 2026)

139 subnets triaged · 12 grade A · 59 with at least one red flag.

| NetUID | Subnet | Score | Grade | Emission % | Burn % | Miners | Flags |
|---:|---|---:|:---:|---:|---:|---:|---|
| 120 | Affine | 91.5 | A | 4.9958 | 0.2 | 216 | — |
| 51 | lium.io | 87.5 | A | 12.9793 | 0.0 | 67 | — |
| 64 | Chutes | 86.7 | A | 7.1724 | 0.0 | 14 | — |
| 44 | Score | 82.7 | A | 3.2581 | 0.0 | 13 | — |
| 8 | Vanta | 80.7 | A | 4.6195 | 0.0 | 18 | — |

Full snapshot: [`sample-output.json`](sample-output.json).
`python3 taotriage.py --netuid 64` shows exactly why Chutes scores 86.7
(emission 20/20, burn 20/20, miners 7.7/15, decentralisation 11.7/15,
liquidity 15/15, holders 10/10, momentum 2.4/5).

## Why this, for Track 2

- **Onboarding friction is the problem.** Existing explorers show raw
  numbers; none tell a newcomer "these 47 subnets look healthy, these 59
  have a red flag, and here is the evidence for each."
- **Agent-ready.** `--format json` gives AI agents and scripts a stable,
  explainable subnet-health signal with no key and no wallet — the same
  engine powers the human dashboard.
- **Honest by construction.** Itemised parts, capped momentum, explicit
  flags, open weights. A subnet cannot buy or pump its way to an A.

## Roadmap

- Historical score tracking + alerts (burn spikes, dereg-risk changes)
- Miner/validator ROI estimator per subnet (registration cost vs emission)
- Metagraph-level checks (validator concentration, weight-copying signals)
- Hosted API + embeddable badge ("TaoTriage grade A") for subnet READMEs

## Disclosure

Built from scratch during the 2026 Bittensor Global Hackathon window
(17 Dec 2026). No pre-existing project code. Solo entry.

## License

MIT — see [LICENSE](LICENSE).

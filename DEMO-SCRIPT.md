# TaoTriage Demo Video Script (2–3 minutes, screen recording)

Record the dashboard + terminal. Speak English (simple is fine) or use
on-screen captions. No face needed.

1. **(0:00) Hook** — Dashboard open, stats visible.
   "Bittensor has 139 subnets. If you're new, where do you start — and
   which subnets should you avoid? TaoTriage answers that in seconds."
2. **(0:20) The triage** — Scroll the ranked table; point at grades.
   "Every subnet gets a 0-to-100 health score. Today only 12 earn an A,
   and 59 carry at least one red flag."
3. **(0:45) Explainability** — Click SN64 Chutes; breakdown opens.
   "Every point is itemised: emission, miner burn, active miners,
   decentralisation, liquidity, holders, capped momentum. No black box."
4. **(1:10) Red flags** — Filter "No red flags only" off/on; search a
   flagged subnet (e.g. one with miner_burn_100pct).
   "A subnet burning 100% of miner emission, or with zero active miners,
   is flagged before you waste registration costs on it."
5. **(1:40) CLI / agents** — Terminal: `python3 taotriage.py --top 10`,
   then `python3 taotriage.py --netuid 64`, then `--format json | head`.
   "Same engine as a zero-dependency CLI. JSON output means AI agents and
   scripts can use subnet health as a signal — no API key, no wallet."
6. **(2:10) Close** — Back to dashboard, refresh live data.
   "Read-only, free, open-source. TaoTriage: start on a healthy subnet,
   avoid the traps, see the evidence. Thank you."

Upload to YouTube (unlisted/public) or Loom; paste the URL into HackQuest.

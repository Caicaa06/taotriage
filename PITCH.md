# TaoTriage — Short Pitch / Go-to-Market

**Track 2: Developer Tools & Infrastructure (monitoring & analytics)**

## Problem
Bittensor has 139 live subnets and excellent raw-data explorers, but a new
miner, validator, or builder still cannot answer the first question:
*where do I start, and what should I avoid?* On 17 Dec 2026, 59 of 139
subnets carried at least one serious red flag (100% miner burn, zero active
miners, top-10 holders owning ≥90%, emission disabled, thin liquidity,
high deregistration risk) — invisible until you already know where to look.

## Product
TaoTriage triages every subnet into an explainable 0–100 health score
(grades A–E) with itemised components and explicit red flags:
- **CLI** (Python stdlib only, zero install): ranked table, per-subnet
  breakdown, and JSON/CSV/Markdown output for scripts and AI agents.
- **Web dashboard** (single HTML file): live search, grade/flag filters,
  click any subnet for its full score breakdown.
- **Read-only & free:** public Taoswap API, no wallet, no API key, no TAO.

Scoring is honest by construction: log scales (size ≠ health), momentum
capped at 5/100 (a pump cannot buy an A), emission-disabled subnets capped
at 20, and every point itemised so users can disagree with the weights and
still use the evidence.

## Who it serves
1. **New miners/validators** choosing a first subnet without burning
   registration costs on a dead or fully-burned subnet.
2. **Builders/agents** that need a stable, keyless subnet-health signal to
   route work (inference, compute, data) toward healthy subnets.
3. **Subnet owners** who want an embeddable, credible health grade.

## Go-to-market
- **Now (free/open-source):** GitHub repo + GitHub Pages dashboard; share in
  Federation/Bittensor community channels as a newcomer onboarding tool.
- **Next:** historical tracking + alerts (burn spikes, dereg-risk changes),
  miner ROI estimator, embeddable "TaoTriage grade" badge for subnet
  READMEs — distribution through the subnets themselves.
- **Monetisation (later, optional):** hosted API with history/alerts for
  teams and agents; the core triage stays free and open. No token, no
  pay-to-rank — ever; that would destroy the product's only asset, trust.

## Why now
Subnet count keeps growing while newcomer guidance does not. The first
tool that honestly says "start here, avoid that, here's why" becomes the
default front door for new Bittensor builders.

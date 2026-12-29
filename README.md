# Agent Bounty Escrow on Stellar

AI agents can earn bounties, but who holds the money while work is in
progress? This demo locks a bounty in a **2-of-3 multisig escrow** on
Stellar testnet — sponsor, worker agent, arbiter. No single party can
move funds alone.

## Flow
1. **Lock** — sponsor creates escrow account, funds bounty, sets
   2-of-3 multisig (threshold 2).
2. **Proof** — worker anchors `sha256(bounty+worker+deliverable)`
   on-chain via ManageData.
3. **Release** — sponsor approves + worker countersigns → payment.
4. **Refund** — deadline/dispute: sponsor + arbiter → refund,
   worker cannot block.

## Run (zero cost, testnet)
```bash
python3 -m venv .venv && .venv/bin/pip install stellar-sdk
.venv/bin/python escrow.py   # writes result.json with tx hashes
```

## Verified run (2026-12-27)
Two scenarios executed on testnet, 8 transactions total.
See `result.json` for hashes and Stellar Expert links, and
`demo.html` for a visual walkthrough.

- Happy path: 10 XLM released to worker
  (`2327dca58ded29821b0232cf3a0cad7390417bfd9cf2bdd630b9865eb781f6c6`)
- Timeout refund: 10 XLM refunded to sponsor
  (`fcc114d6340566e51a394367a37f0611ddfd4fdcf479019d85e5bb0c192a531f`)

## Why Stellar
~5s finality, sub-cent fees, native multisig — agent micropayments
and bounty escrow without smart-contract complexity. Next step:
Soroban contract for fully trustless deadline enforcement.

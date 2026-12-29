# DoraHacks 提交包（备好待粘贴）

赛道：Stellar Hacks: Full Orbit，奖池 $10,000、Top10 有奖
截止：2026-12-30 04:00 北京时间（2026-12-29 20:00 UTC）
状态：演示已在 Stellar testnet 实跑成功（8 笔交易、零成本）；尚未注册 DoraHacks、尚未公开仓库、尚未提交。注册需用户本人完成，公开仓库与提交等用户确认后再做。

## Title
Agent Bounty Escrow on Stellar

## Tagline
2-of-3 multisig escrow for AI-agent bounties: proof anchored on-chain, release and refund both verified live on Stellar testnet.

## Description（粘贴版）
AI agents can earn bounties, but who holds the money while work is in progress? Agent Bounty Escrow locks a bounty in a 2-of-3 multisig escrow on Stellar — sponsor, worker agent, and arbiter. No single party can move funds alone.

Flow:
1. Lock — the sponsor creates an escrow account, funds the bounty, and sets 2-of-3 multisig (threshold 2).
2. Proof — the worker anchors sha256(bounty + worker + deliverable) on-chain via ManageData.
3. Release — sponsor approves and worker countersigns, payment is released.
4. Refund — on deadline or dispute, sponsor + arbiter refund; the worker cannot block it.

Verified live on Stellar testnet on 2026-12-27, two scenarios, 8 transactions total, zero cost:
- Happy path: 10 XLM released to the worker — https://stellar.expert/explorer/testnet/tx/2327dca58ded29821b0232cf3a0cad7390417bfd9cf2bdd630b9865eb781f6c6
- Timeout refund: 10 XLM refunded to the sponsor — https://stellar.expert/explorer/testnet/tx/fcc114d6340566e51a394367a37f0611ddfd4fdcf479019d85e5bb0c192a531f

Why Stellar: ~5s finality, sub-cent fees, and native multisig make agent micropayments and bounty escrow work without smart-contract complexity. Next step: a Soroban contract for fully trustless deadline enforcement.

## Tech / links to fill at submission
- Repo: 待公开后填（本地文件：README.md、escrow.py、demo.html、result.json）
- Demo: demo.html（视觉走查页，含全部 8 笔交易链接）
- Proof txs: 见上两条释放/退款交易，其余 6 笔在 result.json

## 提交前清单
- [ ] 用户本人注册 DoraHacks
- [ ] 用户确认后公开 GitHub 仓库（不含任何个人信息、密钥、助记词）
- [ ] 粘贴上面 Title / Tagline / Description，填仓库链接
- [ ] 提交后截图/链接回报用户，只报效果不报代码

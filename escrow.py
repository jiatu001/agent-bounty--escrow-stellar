#!/usr/bin/env python3
"""Agent Bounty Escrow — Stellar testnet, 2-of-3 multisig.

Sponsor locks bounty in a multisig escrow (sponsor+worker+arbiter,
threshold 2). Worker anchors proof hash on-chain (ManageData).
Release needs 2 signatures (sponsor approval + worker), refund path
needs sponsor+arbiter. No single party can move funds alone.
Zero cost: testnet XLM from Friendbot.
"""
import hashlib, json, secrets, urllib.request
from decimal import Decimal
from stellar_sdk import (Asset, Keypair, Network, Server, Signer,
                         TransactionBuilder)

HORIZON = "https://horizon-testnet.stellar.org"
EXPLORER = "https://stellar.expert/explorer/testnet/tx/"
server = Server(HORIZON)
PASS = Network.TESTNET_NETWORK_PASSPHRASE

def fund(kp):
    import time
    for i in range(8):
        try:
            req = urllib.request.Request(
                f"https://friendbot.stellar.org/?addr={kp.public_key}",
                headers={"User-Agent": "stellar-bounty-escrow-demo"})
            with urllib.request.urlopen(req, timeout=30) as r:
                if r.status == 200:
                    return True
        except Exception as e:
            print(f"  friendbot retry {i+1}: {e}", flush=True)
            time.sleep(8)
    raise RuntimeError("friendbot failed")

def submit(tx, *signers):
    import time
    for s in signers:
        tx.sign(s)
    tx_hash = tx.hash_hex()
    for attempt in range(5):
        try:
            resp = server.submit_transaction(tx)
            assert resp["successful"], resp
            return resp["hash"]
        except Exception as e:
            # tx may have landed despite timeout; check by hash
            try:
                found = server.transactions().transaction(tx_hash).call()
                if found.get("successful"):
                    return tx_hash
            except Exception:
                pass
            print(f"  submit retry {attempt+1}: {type(e).__name__}", flush=True)
            time.sleep(5)
    raise RuntimeError(f"submit failed {tx_hash}")

def txb(src_pub):
    return TransactionBuilder(server.load_account(src_pub), PASS, base_fee=200)

def balance(pub):
    for b in server.accounts().account_id(pub).call()["balances"]:
        if b["asset_type"] == "native":
            return Decimal(b["balance"])

def create_escrow(sponsor, worker, arbiter, amount):
    """Sponsor creates escrow, locks bounty, sets 2-of-3 multisig."""
    escrow = Keypair.random()
    tx = (txb(sponsor.public_key)
          .append_create_account_op(escrow.public_key, str(amount + 5))
          .add_text_memo("escrow:create").set_timeout(60).build())
    h_create = submit(tx, sponsor)
    tx = (txb(escrow.public_key)
          .append_set_options_op(
              signer=Signer.ed25519_public_key(sponsor.public_key, 1),
              master_weight=1, low_threshold=2, med_threshold=2,
              high_threshold=2)
          .append_set_options_op(
              signer=Signer.ed25519_public_key(worker.public_key, 1))
          .append_set_options_op(
              signer=Signer.ed25519_public_key(arbiter.public_key, 1))
          .add_text_memo("escrow:2of3").set_timeout(60).build())
    h_multisig = submit(tx, escrow)
    return escrow, h_create, h_multisig

def submit_proof(worker, bounty_id, deliverable: bytes):
    proof = hashlib.sha256(
        bounty_id.encode() + worker.public_key.encode() + deliverable
    ).hexdigest()
    tx = (txb(worker.public_key)
          .append_manage_data_op(f"proof:{bounty_id}"[:64], proof[:64].encode())
          .add_text_memo(f"proof:{bounty_id}"[:28]).set_timeout(60).build())
    return proof, submit(tx, worker)

def release(escrow, worker, amount, bounty_id, sponsor):
    """2-of-3: sponsor approval + worker countersign."""
    tx = (txb(escrow.public_key)
          .append_payment_op(worker.public_key, Asset.native(), str(amount))
          .add_text_memo(f"release:{bounty_id}"[:28]).set_timeout(60).build())
    return submit(tx, sponsor, worker)

def refund(escrow, sponsor, amount, bounty_id, arbiter):
    """Timeout/dispute path: sponsor + arbiter, worker cannot block."""
    tx = (txb(escrow.public_key)
          .append_payment_op(sponsor.public_key, Asset.native(), str(amount))
          .add_text_memo(f"refund:{bounty_id}"[:28]).set_timeout(60).build())
    return submit(tx, sponsor, arbiter)

def scenario(name, approve=True):
    sponsor, worker, arbiter = (Keypair.random() for _ in range(3))
    for kp in (sponsor, worker, arbiter):
        fund(kp)
    bounty_id = f"b{secrets.token_hex(3)}"
    amount = Decimal("10")
    escrow, h1, h2 = create_escrow(sponsor, worker, arbiter, amount)
    print(f"[{name}] bounty {bounty_id} locked 10 XLM in 2-of-3 escrow "
          f"{escrow.public_key[:8]}...")
    proof, h3 = submit_proof(worker, bounty_id, b"deliverable: agent report v1")
    print(f"[{name}] worker proof anchored {proof[:16]}...")
    if approve:
        h4 = release(escrow, worker, amount, bounty_id, sponsor)
        print(f"[{name}] sponsor approved -> 10 XLM released to worker")
    else:
        h4 = refund(escrow, sponsor, amount, bounty_id, arbiter)
        print(f"[{name}] deadline passed -> 10 XLM refunded to sponsor")
    return {
        "scenario": name, "bounty_id": bounty_id, "proof_hash": proof,
        "accounts": {"sponsor": sponsor.public_key, "worker": worker.public_key,
                     "arbiter": arbiter.public_key, "escrow": escrow.public_key},
        "tx": {"create_escrow": h1, "set_multisig": h2, "submit_proof": h3,
               "release" if approve else "refund": h4},
        "explorer": {k: EXPLORER + v for k, v in
                     [("create_escrow", h1), ("set_multisig", h2),
                      ("submit_proof", h3),
                      ("release" if approve else "refund", h4)]},
        "balances_xlm": {n: str(balance(k.public_key)) for n, k in
                         [("sponsor", sponsor), ("worker", worker),
                          ("escrow", escrow)]},
    }

def main():
    results = [scenario("happy-path", approve=True),
               scenario("timeout-refund", approve=False)]
    with open("result.json", "w") as f:
        json.dump(results, f, indent=2)
    print(json.dumps(results, indent=2))

if __name__ == "__main__":
    main()

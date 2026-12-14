#!/usr/bin/env python3
"""Check whether a customer paid an order in USDT (TRC20) or USDC: no node, no explorer scraping.

Usage:
  python3 verify.py <your_wallet> <amount> [order_id] [chain]
  python3 verify.py TQn9Y2khEsLJW1ChVWFMSMeRDow5KcbLSE 29.99 order-1042 tron

No API key: uses the free preview (5 real checks per day per IP).
With a key:  export PAYCHECK_API_KEY=sk_live_...   (get one at https://paycheck-api-2rrb.onrender.com/#pricing)
"""
from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

API = os.environ.get("PAYCHECK_BASE_URL", "https://paycheck-api-2rrb.onrender.com")
KEY = os.environ.get("PAYCHECK_API_KEY", "").strip()


def verify_payment(to: str, amount: str, reference: str | None = None, chain: str = "tron") -> dict:
    params = {"chain": chain, "to": to, "amount": amount}
    if reference:
        params["reference"] = reference  # replay guard: one transfer can only ever pay one order
    if KEY:
        req = urllib.request.Request(f"{API}/v1/payment/verify?{urllib.parse.urlencode(params)}",
                                     headers={"Authorization": f"Bearer {KEY}"})
    else:
        body = json.dumps({"endpoint": "/v1/payment/verify", "input": params}).encode()
        req = urllib.request.Request(f"{API}/preview", data=body, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        return {"error": e.code, **json.loads(e.read() or b"{}")}


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    res = verify_payment(sys.argv[1], sys.argv[2], *(sys.argv[3:5]))
    print(json.dumps(res, indent=2))
    if res.get("paid"):
        print(f"\nPAID: {res.get('received_amount')} {res.get('token')}, tx {res.get('explorer_url')}")
    elif "error" in res:
        print(f"\n{res.get('message', res['error'])}")
    else:
        print(f"\nNot paid yet (status: {res.get('status')}). Poll again in ~15 seconds.")

# Verify a USDT TRC20 (or USDC) payment in 30 lines

Your customer says they paid. Did the USDT actually land in your wallet, for the right amount, with enough confirmations, and only once?

These two zero-dependency scripts answer that with one HTTP call. No Tron node, no TronGrid scraping, no custodial payment processor.

```bash
python3 verify.py TQn9Y2khEsLJW1ChVWFMSMeRDow5KcbLSE 29.99 order-1042 tron
# or
node verify.mjs TQn9Y2khEsLJW1ChVWFMSMeRDow5KcbLSE 29.99 order-1042 tron
```

```json
{
  "paid": true,
  "status": "paid",
  "chain": "tron",
  "token": "USDT",
  "received_amount": "29.99",
  "confirmations": 27,
  "required_confirmations": 19,
  "explorer_url": "https://tronscan.org/#/transaction/8f1c...e2a7",
  "reference": "order-1042"
}
```

`status` is one of `paid`, `overpaid`, `partial`, `confirming`, `pending`, `failed`, `already_claimed`.

## Works without signing up

With no API key, the scripts use the free preview: **5 real checks per day per IP**, no account. That's enough to test against a real payment to your own wallet.

For production volume, get a prepaid key ($15 for 5,000 checks, shown instantly after card payment) at **https://paycheck-api-2rrb.onrender.com/#pricing**, then:

```bash
export PAYCHECK_API_KEY=sk_live_...
```

## Chains

Pass the 4th argument as `tron`, `ethereum`, `base`, `bsc`, `polygon`, `arbitrum` or `solana` (aliases `trc20`, `erc20`, `bep20`, `sol` work too). USDT is the default on Tron, Ethereum and BSC; USDC elsewhere.

Default confirmations: Tron 19 (solidified), Ethereum 3, BSC 3, Polygon 5, Base and Arbitrum 1.

## Things that bite people

- **Two orders, same price.** Give each order a unique amount (29.990417 instead of 29.99) or pass a unique `reference`. With `reference`, one transfer can never be counted for two orders.
- **Shipping too early.** A Tron transfer isn't final until it's solidified (~19 blocks). `confirming` means wait.
- **Partial payments.** Exchanges often deduct a withdrawal fee from the amount sent. You get `partial` with the received amount, never a silent "paid".
- **Polling.** Poll every ~15 seconds from your checkout page. Identical calls within a few seconds are served from cache.

## Other ways to call it

- **WooCommerce plugin**, non-custodial, 0% fees: [stablecoin-paycheck-mcp/woocommerce](https://github.com/Verticle51/stablecoin-paycheck-mcp/tree/main/woocommerce)
- **npm:** `npm i stablecoin-paycheck-mcp` (typed SDK and MCP server for Claude/Cursor)
- **PyPI:** `pip install stablecoin-paycheck`
- **AI agents:** pay per call in USDC on Base via x402, no account needed. See [x402-stablecoin-payment-check](https://github.com/Verticle51/x402-stablecoin-payment-check)
- **REST docs:** https://paycheck-api-2rrb.onrender.com/docs

Read-only and non-custodial: the API never holds or moves funds.

MIT licensed.

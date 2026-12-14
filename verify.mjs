// Check whether a customer paid an order in USDT (TRC20) or USDC. Node 18+, zero dependencies.
//
//   node verify.mjs <your_wallet> <amount> [order_id] [chain]
//   node verify.mjs TQn9Y2khEsLJW1ChVWFMSMeRDow5KcbLSE 29.99 order-1042 tron
//
// No API key: uses the free preview (5 real checks per day per IP).
// With a key:  export PAYCHECK_API_KEY=sk_live_...  (https://paycheck-api-2rrb.onrender.com/#pricing)

const API = process.env.PAYCHECK_BASE_URL ?? "https://paycheck-api-2rrb.onrender.com";
const KEY = (process.env.PAYCHECK_API_KEY ?? "").trim();

export async function verifyPayment({ to, amount, reference, chain = "tron" }) {
  const params = { chain, to, amount, ...(reference ? { reference } : {}) }; // reference = replay guard
  const res = KEY
    ? await fetch(`${API}/v1/payment/verify?${new URLSearchParams(params)}`, {
        headers: { Authorization: `Bearer ${KEY}` },
      })
    : await fetch(`${API}/preview`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ endpoint: "/v1/payment/verify", input: params }),
      });
  const body = await res.json().catch(() => ({}));
  return res.ok ? body : { error: res.status, ...body };
}

if (import.meta.url === `file://${process.argv[1]}`) {
  const [to, amount, reference, chain] = process.argv.slice(2);
  if (!to || !amount) {
    console.log("usage: node verify.mjs <your_wallet> <amount> [order_id] [chain]");
    process.exit(1);
  }
  const r = await verifyPayment({ to, amount, reference, chain });
  console.log(JSON.stringify(r, null, 2));
  if (r.paid) console.log(`\nPAID: ${r.received_amount} ${r.token}, tx ${r.explorer_url}`);
  else if (r.error) console.log(`\n${r.message ?? r.error}`);
  else console.log(`\nNot paid yet (status: ${r.status}). Poll again in ~15 seconds.`);
}

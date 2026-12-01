# x402: pay per call in USDC, no account

`GET /v1/web-search` and `POST /v1/extract` answer a call that carries no key with `402 Payment Required` and a `PAYMENT-REQUIRED` header: the x402 `exact` scheme, in USDC on Base, Arbitrum or Polygon. Sign it, send the same request again with `PAYMENT-SIGNATURE`, and the answer comes back with a `PAYMENT-RESPONSE` header naming the transaction.

See the challenge:

```bash
curl -i -G https://api.specstream.ai/v1/web-search \
  --data-urlencode "q=Who founded Stripe?" \
  --data-urlencode "speed=fast"
```

Run the agent:

```bash
pip install -r requirements.txt
export PAYER_KEY=...          # wallet with USDC on Base
python agent.py "Who founded Stripe?"
```

`agent.py` reads the price from the header before it signs anything and refuses a call above `MAX_USDC_PER_CALL` (default 0.05). On December 1, 2026 the header asked 0.002 USDC for a fast search (`speed=fast`), 0.007 USDC for a default search and 0.002 USDC for each page.

Machine-readable terms: <https://api.specstream.ai/.well-known/x402>. Guide: <https://specstream.ai/x402>.

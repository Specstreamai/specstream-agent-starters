"""An agent that pays for each call in USDC, with no account and no API key (x402).

It searches the live web, then reads the top result, and pays for each call from its own wallet.
Networks offered: Base, Arbitrum, Polygon. The price of a call is in the 402 reply's
PAYMENT-REQUIRED header; this script reads it first and refuses a call priced above MAX_USDC_PER_CALL.

    pip install "x402[evm,httpx]" httpx eth-account
    export PAYER_KEY=...   # private key of a wallet that holds USDC on Base. Never commit it.
    python agent.py "Who founded Stripe?"

Terms for machines: https://api.specstream.ai/.well-known/x402   Guide: https://specstream.ai/x402
"""
import asyncio
import base64
import json
import os
import sys

import httpx
from eth_account import Account
from x402 import x402Client
from x402.http.clients import wrapHttpxWithPayment
from x402.mechanisms.evm.exact import register_exact_evm_client
from x402.mechanisms.evm.signers import EthAccountSigner

API = "https://api.specstream.ai"
BASE = "eip155:8453"
MAX_USDC_PER_CALL = float(os.environ.get("MAX_USDC_PER_CALL", "0.05"))


def quoted_price(challenge: httpx.Response) -> float:
    """Price in USDC that the 402 asks for on Base (USDC has 6 decimals)."""
    if challenge.status_code != 402:
        raise RuntimeError("expected 402, got %s" % challenge.status_code)
    header = challenge.headers["PAYMENT-REQUIRED"]
    terms = json.loads(base64.b64decode(header + "=" * (-len(header) % 4)))
    offer = next(a for a in terms["accepts"] if a["network"] == BASE)
    return int(offer["amount"]) / 1_000_000


async def paid(http, method: str, path: str, **kwargs) -> dict:
    async with httpx.AsyncClient(timeout=30) as plain:
        price = quoted_price(await plain.request(method, API + path, **kwargs))
    if price > MAX_USDC_PER_CALL:
        raise RuntimeError("%s costs %.4f USDC, above the cap of %.4f" % (path, price, MAX_USDC_PER_CALL))
    reply = await http.request(method, API + path, **kwargs)
    reply.raise_for_status()
    print("paid %.4f USDC for %s" % (price, path), file=sys.stderr)
    return reply.json()["data"]


async def main(question: str) -> None:
    client = x402Client()
    register_exact_evm_client(client, EthAccountSigner(Account.from_key(os.environ["PAYER_KEY"])))
    async with wrapHttpxWithPayment(client, timeout=60) as http:
        found = await paid(http, "GET", "/v1/web-search", params={"q": question, "speed": "fast"})
        if found.get("answer"):
            print("answer:", found["answer"])
        sources = found.get("sources", [])
        for s in sources[:5]:
            print("-", s["title"], s["url"])
        if sources:
            pages = await paid(http, "POST", "/v1/extract", json={"urls": [sources[0]["url"]], "format": "markdown"})
            page = pages["results"][0]
            print("\n" + page["url"], page["status"])
            print((page.get("text") or "")[:1500])


if __name__ == "__main__":
    asyncio.run(main(" ".join(sys.argv[1:]) or "Who founded Stripe?"))

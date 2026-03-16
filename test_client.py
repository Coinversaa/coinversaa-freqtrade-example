"""
Quick test script to verify your Coinversaa API key works.

Usage:
    1. Copy .env.example to .env and add your API key
    2. pip install requests python-dotenv
    3. python test_client.py
"""

import json
import os
import sys

from dotenv import load_dotenv

from coinversaa_client import CoinversaaClient

load_dotenv()

api_key = os.getenv("COINVERSAA_API_KEY", "")
if not api_key or api_key == "your-api-key-here":
    print("Set your API key in .env first.")
    print("  cp .env.example .env")
    print("  # then edit .env with your key from https://coinversaa.ai/developers")
    sys.exit(1)

client = CoinversaaClient(api_key=api_key)


def test(name, result):
    ok = bool(result and result.get("success", True))
    status = "PASS" if ok else "FAIL"
    print(f"  [{status}] {name}")
    if ok and result:
        print(f"         {json.dumps(result, indent=2)[:200]}...")
    elif not ok:
        print(f"         Response: {result}")
    print()
    return ok


print("Testing Coinversaa API client\n")

results = [
    test("Smart money bias (ETH)", client.get_smart_money_bias("ETH")),
    test("Whale positions (top 3)", client.get_whale_positions(limit=3)),
    test("Liquidation clusters (BTC)", client.get_liquidation_clusters("BTC", buckets=5)),
    test("Cohort summary", client.get_cohort_summary()),
]

passed = sum(results)
print(f"Results: {passed}/{len(results)} passed")

if passed == len(results):
    print("All good — your API key works and endpoints are responding.")
else:
    print("Some endpoints failed. Check your API key and network connection.")

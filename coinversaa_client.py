"""
Coinversaa API Client
~~~~~~~~~~~~~~~~~~~~~

A lightweight Python wrapper for the Coinversaa REST API.
Provides access to smart money signals, whale/cohort positions,
liquidation clusters, and cohort performance data.

Usage:
    from coinversaa_client import CoinversaaClient

    client = CoinversaaClient(api_key="your-api-key")
    bias = client.get_smart_money_bias("ETH")
"""

import logging
from typing import Optional

import requests

logger = logging.getLogger(__name__)

BASE_URL = "https://staging.api.coinversaa.ai"


class CoinversaaClient:
    """Simple client for the Coinversaa Public API."""

    def __init__(self, api_key: str, base_url: str = BASE_URL, timeout: int = 10):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({
            "X-API-Key": api_key,
            "Accept": "application/json",
        })

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _get(self, path: str, params: Optional[dict] = None) -> dict:
        """Make a GET request and return the parsed JSON response."""
        url = f"{self.base_url}/api/public/v1{path}"
        try:
            resp = self.session.get(url, params=params, timeout=self.timeout)
            resp.raise_for_status()
            return resp.json()
        except requests.RequestException as exc:
            logger.error("Coinversaa API error: %s %s -> %s", "GET", path, exc)
            return {}

    # ------------------------------------------------------------------
    # Smart Money / Cohort Bias
    # ------------------------------------------------------------------

    def get_smart_money_bias(self, coin: str) -> dict:
        """
        Get the long/short bias of each trader cohort for a given coin.

        Returns bias data broken down by PnL tier (money_printer, smart_money,
        grinder, etc.) with long/short counts, notional, and net bias score.

        Example response:
            {
                "coin": "ETH",
                "biases": [
                    {
                        "pnlTier": "money_printer",
                        "longCount": 28,
                        "shortCount": 85,
                        "longNotional": 94200000,
                        "shortNotional": 287000000,
                        "netBias": -0.504,
                        "biasLabel": "short"
                    },
                    ...
                ]
            }
        """
        return self._get(f"/live/cohort-bias/{coin.upper()}")

    # ------------------------------------------------------------------
    # Whale / Cohort Positions
    # ------------------------------------------------------------------

    def get_whale_positions(self, limit: int = 50) -> dict:
        """
        Get current positions held by whale-tier traders.

        Returns open positions from the "whale" size tier, including
        each trader's PnL tier, entry price, unrealized PnL, and notional.

        Args:
            limit: Number of positions to return (max 200).
        """
        return self.get_cohort_positions(
            tier_type="size", tier="whale", limit=limit
        )

    def get_cohort_positions(
        self,
        tier_type: str = "pnl",
        tier: str = "money_printer",
        limit: int = 50,
    ) -> dict:
        """
        Get current open positions for a specific trader cohort.

        Args:
            tier_type: "pnl" or "size".
            tier:      Tier name. PnL tiers: money_printer, smart_money,
                       grinder, breakeven, losing_money, giga_rekt.
                       Size tiers: leviathan, whale, shark, dolphin,
                       fish, shrimp.
            limit:     Number of positions to return (max 200).
        """
        params = {"limit": limit}
        return self._get(
            f"/pulse/cohorts/{tier_type}/{tier}/positions", params=params
        )

    # ------------------------------------------------------------------
    # Liquidation Clusters
    # ------------------------------------------------------------------

    def get_liquidation_clusters(
        self,
        coin: str,
        buckets: int = 50,
        price_range_pct: float = 30.0,
    ) -> dict:
        """
        Get a liquidation heatmap for a coin.

        Returns price buckets with the number of long/short positions at risk
        of liquidation and their notional value. Useful for identifying
        liquidation walls and potential squeeze zones.

        Args:
            coin:            Coin symbol (e.g. "BTC").
            buckets:         Number of price buckets (max 100).
            price_range_pct: Price range around current price in % (max 50).
        """
        params = {"buckets": buckets, "range": price_range_pct}
        return self._get(
            f"/live/liquidation-heatmap/{coin.upper()}", params=params
        )

    # ------------------------------------------------------------------
    # Cohort Performance
    # ------------------------------------------------------------------

    def get_cohort_summary(self) -> dict:
        """
        Get a summary of all trader cohorts.

        Returns aggregate stats for each PnL tier and size tier, including
        wallet count, total PnL, average win rate, and volume.
        """
        return self._get("/pulse/cohorts/summary")

    def get_cohort_history(
        self,
        tier_type: str = "pnl",
        tier: str = "money_printer",
        days: int = 30,
    ) -> dict:
        """
        Get historical daily performance for a specific cohort.

        Returns daily wallet count, total PnL, avg win rate, and volume
        for the specified number of days.

        Args:
            tier_type: "pnl" or "size".
            tier:      Tier name (e.g. "money_printer", "whale").
            days:      Number of days of history (max 365).
        """
        params = {"days": days}
        return self._get(
            f"/pulse/cohorts/{tier_type}/{tier}/history", params=params
        )

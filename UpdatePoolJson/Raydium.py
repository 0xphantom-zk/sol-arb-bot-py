import requests
import json
from datetime import datetime, timezone
from typing import List, Dict, Any, Optional
import os
from dotenv import load_dotenv

load_dotenv()

min_tvl = int(os.getenv("MIN_TVL", 50_000))
min_volume_24h = int(os.getenv("MIN_VOLUME_24H", 0))


class RaydiumClient:
    BASE_URL = "https://api-v3.raydium.io"

    def __init__(self, timeout: int = 30):
        self.timeout = timeout
        self.session = requests.Session()

    def fetch_pools(self) -> List[Dict[str, Any]]:
        url = f"{self.BASE_URL}/pools/info/list"
        params = {
            "poolType": "all",
            "poolSortField": "liquidity",
            "sortType": "desc",
            "pageSize": 1000,
            "page": 1,
        }
        response = self.session.get(url, params=params, timeout=self.timeout)
        response.raise_for_status()

        payload = response.json()

        # Raydium wraps responses in { success, data, ... }
        if not payload.get("success"):
            raise RuntimeError(f"Raydium API error: {payload.get('msg', 'Unknown')}")

        # The actual pool list lives in data.data
        return payload.get("data", {}).get("data", [])

    def filter_pools(
        self,
        pools: List[Dict[str, Any]],
    ) -> List[Dict[str, Any]]:
        filtered = []
        for pool in pools:
            tvl = pool.get("tvl", 0)
            volume_24h = pool.get("day", {}).get("volume", 0)

            if tvl < min_tvl:
                continue
            if min_volume_24h is not None and volume_24h < min_volume_24h:
                continue

            filtered.append(pool)

        return filtered

    def save_to_file(
        self,
        pools: List[Dict[str, Any]],
        filename: str = "raydium_filtered_pools.json",
    ) -> None:
        output = {
            "fetched_at": datetime.now(timezone.utc).isoformat(),
            "pool_count": len(pools),
            "pools": pools,
        }

        with open(filename, "w") as f:
            json.dump(output, f, indent=2)

    def get_filtered_pools(self) -> List[Dict[str, Any]]:
        raw = self.fetch_pools()
        return self.filter_pools(raw)

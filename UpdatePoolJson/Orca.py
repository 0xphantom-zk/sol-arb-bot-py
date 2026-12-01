import requests
import json
from datetime import datetime, timezone
from typing import List, Dict, Any
import os
from dotenv import load_dotenv

load_dotenv()
min_tvl = int(os.getenv("MIN_TVL", 50000))
min_volume_24h = int(os.getenv("MIN_VOLUME_24H", 0))


class OrcaClient:
    BASE_URL = "https://api.orca.so/v2/solana"

    def __init__(self, timeout: int = 30):
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update(
            {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            }
        )

    def fetch_pools(self) -> List[Dict[str, Any]]:
        url = f"{self.BASE_URL}/pools"

        params = {
            "size": 1000,  # Maximum pools per request
            "sortBy": "tvl",  # Sort by TVL
            "sortDirection": "desc",  # Descending order
            "stats": "24h",  # Hydrate only 24h stats to reduce response size
        }

        response = self.session.get(url, params=params, timeout=self.timeout)
        response.raise_for_status()

        payload = response.json()

        return payload.get("data", [])

    def filter_pools(self, pools: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Apply local filters based on TVL and 24h volume.
        """
        filtered = []
        for pool in pools:

            tvl = float(pool.get("tvlUsdc", 0))
            volume_24h = float(pool.get("volume24hUsdc", 0))

            if tvl < min_tvl:
                continue
            if min_volume_24h is not None and volume_24h < min_volume_24h:
                continue

            filtered.append(pool)

        return filtered

    def save_to_file(
        self,
        pools: List[Dict[str, Any]],
        filename: str = "orca_filtered_pools.json",
    ) -> None:
        """
        Save the filtered pool list to a JSON file with a timestamp.
        """
        output = {
            "fetched_at": datetime.now(timezone.utc).isoformat(),
            "pool_count": len(pools),
            "pools": pools,
        }

        os.makedirs(os.path.dirname(filename), exist_ok=True)

        with open(filename, "w") as f:
            json.dump(output, f, indent=2)

    def get_filtered_pools(self) -> List[Dict[str, Any]]:
        """
        Convenience method to fetch and filter in one call.
        """
        raw = self.fetch_pools()
        return self.filter_pools(raw)

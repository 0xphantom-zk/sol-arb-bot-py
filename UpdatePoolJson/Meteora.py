import requests
import json
from datetime import datetime, timezone
from typing import List, Dict, Any, Optional
import os
from dotenv import load_dotenv

# Load environment variables (ensure you have MIN_TVL and MIN_VOLUME_24H in your .env)
load_dotenv()
min_tvl = int(os.getenv("MIN_TVL", 50000))
min_volume_24h = int(os.getenv("MIN_VOLUME_24H", 0))


class MeteoraClient:
    # Meteora DLMM Data API base URL
    BASE_URL = "https://dlmm.datapi.meteora.ag"

    def __init__(self, timeout: int = 30):
        self.timeout = timeout
        self.session = requests.Session()

    def fetch_pools(self) -> List[Dict[str, Any]]:
        """
        Fetch a paginated list of DLMM pools from Meteora.
        """
        url = f"{self.BASE_URL}/pools"

        # Meteora DLMM API uses page-based pagination and sorting parameters
        params = {
            "page": 1,
            "page_size": 1000,  # Max limit (verify if API restricts, 1000 is standard)
            "sort_by": "tvl:desc",  # Sort by TVL descending
        }

        response = self.session.get(url, params=params, timeout=self.timeout)
        response.raise_for_status()

        payload = response.json()

        # Meteora API usually wraps data in a 'data' or 'pools' field
        # Check the structure based on current API behavior
        return payload.get("data", [])

    def filter_pools(self, pools: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Apply local filters based on TVL and 24h volume.
        """
        filtered = []
        for pool in pools:
            # Meteora DLMM response structure typically includes 'tvl' and 'volume_24h'
            # Adjust keys based on actual response
            tvl = pool.get("tvl", 0)
            volume_24h = pool.get("volume_24h", 0)

            if tvl < min_tvl:
                continue
            if min_volume_24h is not None and volume_24h < min_volume_24h:
                continue

            filtered.append(pool)

        return filtered

    def save_to_file(
        self,
        pools: List[Dict[str, Any]],
        filename: str = "meteora_filtered_pools.json",
    ) -> None:
        """
        Save the filtered pool list to a JSON file with a timestamp.
        """
        output = {
            "fetched_at": datetime.now(timezone.utc).isoformat(),
            "pool_count": len(pools),
            "pools": pools,
        }

        # Ensure the directory exists
        os.makedirs(os.path.dirname(filename), exist_ok=True)

        with open(filename, "w") as f:
            json.dump(output, f, indent=2)

    def get_filtered_pools(self) -> List[Dict[str, Any]]:
        """
        Convenience method to fetch and filter in one call.
        """
        raw = self.fetch_pools()
        return self.filter_pools(raw)

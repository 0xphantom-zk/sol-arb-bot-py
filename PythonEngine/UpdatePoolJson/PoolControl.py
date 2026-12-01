import time
from datetime import datetime

# Import your existing clients
from Raydium import RaydiumClient
from Meteora import MeteoraClient
from Orca import OrcaClient


class PoolController:
    def __init__(self):
        # Instantiate all three clients
        self.raydium = RaydiumClient()
        self.meteora = MeteoraClient()
        self.orca = OrcaClient()

    def update_all_jsons(self):
        """
        Fetches data from all 3 DEXs and saves them to their respective JSON files.
        """
        print(
            f"\n[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Starting hourly pool updates..."
        )

        # 1. Raydium
        try:
            print("Fetching Raydium...")
            ray_pools = self.raydium.get_filtered_pools()
            self.raydium.save_to_file(
                ray_pools, filename="PythonEngine/PoolData/raydium_pools.json"
            )
            print(f"✅ Raydium: {len(ray_pools)} pools saved.")
        except Exception as e:
            print(f"❌ Raydium failed: {e}")

        # 2. Meteora
        try:
            print("Fetching Meteora...")
            met_pools = self.meteora.get_filtered_pools()
            self.meteora.save_to_file(
                met_pools, filename="PythonEngine/PoolData/meteora_pools.json"
            )
            print(f"✅ Meteora: {len(met_pools)} pools saved.")
        except Exception as e:
            print(f"❌ Meteora failed: {e}")

        # 3. Orca
        try:
            print("Fetching Orca...")
            orca_pools = self.orca.get_filtered_pools()
            self.orca.save_to_file(
                orca_pools, filename="PythonEngine/PoolData/orca_pools.json"
            )
            print(f"✅ Orca: {len(orca_pools)} pools saved.")
        except Exception as e:
            print(f"❌ Orca failed: {e}")

        print("All updates complete.")

    def run_time(self, interval=300):
        """
        Runs the fetch immediately, then loops every `interval` seconds.
        """
        print("🚀 PoolController started. Updating JSON files every 5 minutes.")

        while True:
            self.update_all_jsons()

            print(f"\nWaiting {interval} seconds until next update...")

            time.sleep(interval)

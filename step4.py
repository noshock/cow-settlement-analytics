import os
from dotenv import load_dotenv
from web3 import Web3
from pipeline.fetch import get_logs_chunked
from pipeline.decode import decode_logs

load_dotenv()
w3 = Web3(Web3.HTTPProvider(os.getenv("ETH_RPC_URL")))

latest = w3.eth.block_number
logs = get_logs_chunked(w3, latest - 50, latest)
data = decode_logs(logs)

print("Settlements:", len(data["settlements"]))
print("Trades:", len(data["trades"]))
print("Interactions:", len(data["interactions"]))
print("\nFirst trade:")
for k, v in data["trades"][0].items():
    print(f"  {k}: {v}")
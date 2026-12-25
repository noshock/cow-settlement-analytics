import os
from dotenv import load_dotenv
from web3 import Web3
from pipeline.fetch import get_logs_chunked, TRADE_TOPIC, SETTLEMENT_TOPIC

load_dotenv()
w3 = Web3(Web3.HTTPProvider(os.getenv("ETH_RPC_URL")))

latest = w3.eth.block_number
logs = get_logs_chunked(w3, latest - 300, latest)   # ~1 hour, small test

kinds = {TRADE_TOPIC: 0, SETTLEMENT_TOPIC: 0}
for log in logs:
    t = "0x" + log["topics"][0].hex().removeprefix("0x")
    if t in kinds:
        kinds[t] += 1

print("Total logs:", len(logs))
print("Trades:", kinds[TRADE_TOPIC], "| Settlements:", kinds[SETTLEMENT_TOPIC])
import os, sys
from dotenv import load_dotenv
from web3 import Web3
from pipeline.fetch import get_logs_chunked, get_block_timestamps
from pipeline.decode import decode_logs
from pipeline.db import connect, load

load_dotenv()
w3 = Web3(Web3.HTTPProvider(os.getenv("ETH_RPC_URL")))

blocks = int(sys.argv[1]) if len(sys.argv) > 1 else 300   # how many recent blocks
latest = w3.eth.block_number

con = connect()
window = 500
for start in range(latest - blocks, latest + 1, window):
    end = min(start + window - 1, latest)
    print(f"Window {start}-{end}")
    logs = get_logs_chunked(w3, start, end)
    data = decode_logs(logs)
    stamps = get_block_timestamps(w3, [s["block_number"] for s in data["settlements"]])
    load(con, data, stamps)

for table in ["settlements", "trades", "interactions"]:
    print(table, con.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0])
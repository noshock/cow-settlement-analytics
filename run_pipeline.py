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

logs = get_logs_chunked(w3, latest - blocks, latest)
data = decode_logs(logs)
stamps = get_block_timestamps(w3, [s["block_number"] for s in data["settlements"]])

con = connect()
load(con, data, stamps)

for table in ["settlements", "trades", "interactions"]:
    print(table, con.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0])
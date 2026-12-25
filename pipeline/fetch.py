from web3 import Web3
import time

SETTLEMENT_CONTRACT = Web3.to_checksum_address("0x9008D19f58AAbD9eD0D60971565AA8510560ab41")

def topic(sig):
    return "0x" + Web3.keccak(text=sig).hex().removeprefix("0x")

TRADE_TOPIC = topic("Trade(address,address,address,uint256,uint256,uint256,bytes)")
SETTLEMENT_TOPIC = topic("Settlement(address)")
INTERACTION_TOPIC = topic("Interaction(address,uint256,bytes4)")

def get_logs_chunked(w3, from_block, to_block, chunk=10):
    all_logs = []          # we'll collect every log in here
    start = from_block     # the first block of the current range

    while start <= to_block:                      # keep going until we pass the last block
        end = min(start + chunk - 1, to_block)    # last block of this range (don't go past to_block)

        try:
            # ask Alchemy for logs from our contract, in blocks start..end
            logs = w3.eth.get_logs({
                "address": SETTLEMENT_CONTRACT,
                "fromBlock": start,
                "toBlock": end,
                "topics": [[TRADE_TOPIC, SETTLEMENT_TOPIC, INTERACTION_TOPIC]],
            })
        except Exception as err:
            # Alchemy said no (range too big). Make the chunk smaller and try the SAME range again.
            if chunk <= 10:
                raise RuntimeError(f"Still failing at chunk size 10: {err}")
            chunk = chunk // 2
            print(f"  Too big, retrying with chunk = {chunk}")
            continue                              # go back to the top of the loop, same start

        print(f"  blocks {start}-{end}: {len(logs)} logs")
        all_logs.extend(logs)                     # add this range's logs to our big list
        start = end + 1                           # move to the next range

    return all_logs

def get_block_timestamps(w3, block_numbers, batch_size=10):
    blocks = sorted(set(block_numbers))
    stamps = {}
    i = 0
    while i < len(blocks):
        group = blocks[i:i + batch_size]
        try:
            with w3.batch_requests() as batch:
                for n in group:
                    batch.add(w3.eth.get_block(n))
                results = batch.execute()
        except Exception as err:
            if "429" in str(err):
                print("  rate limited, waiting 2s...")
                time.sleep(2)
                continue
            raise
        for n, block in zip(group, results):
            stamps[n] = block["timestamp"]
        i += batch_size
        time.sleep(0.2)
    print(f"  timestamps: {len(stamps)}/{len(blocks)}")
    return stamps
from eth_abi import decode
from pipeline.fetch import TRADE_TOPIC, SETTLEMENT_TOPIC, INTERACTION_TOPIC


def hex0x(b):
    # bytes -> "0x..." string
    return "0x" + bytes(b).hex()


def topic_to_address(topic):
    # an indexed address is stored in 32 bytes; the real address is the LAST 20 bytes
    return "0x" + bytes(topic)[-20:].hex()


def base_fields(log):
    # fields every event has: which tx, which position in the tx, which block
    return {
        "tx_hash": hex0x(log["transactionHash"]),
        "log_index": log["logIndex"],
        "block_number": log["blockNumber"],
    }


def decode_settlement(log):
    # Settlement(address indexed solver): solver is in topics[1], data is empty
    return {**base_fields(log), "solver": topic_to_address(log["topics"][1])}


def decode_trade(log):
    # Trade(address indexed owner, address sellToken, address buyToken,
    #       uint256 sellAmount, uint256 buyAmount, uint256 feeAmount, bytes orderUid)
    # owner is in topics[1]; the other 6 values are packed in log["data"]
    sell_token, buy_token, sell_amount, buy_amount, fee_amount, order_uid = decode(
        ["address", "address", "uint256", "uint256", "uint256", "bytes"],
        bytes(log["data"]),
    )
    return {
        **base_fields(log),
        "owner": topic_to_address(log["topics"][1]),
        "sell_token": sell_token.lower(),
        "buy_token": buy_token.lower(),
        "sell_amount": sell_amount,
        "buy_amount": buy_amount,
        "fee_amount": fee_amount,
        "order_uid": hex0x(order_uid),
    }


def decode_interaction(log):
    # Interaction(address indexed target, uint256 value, bytes4 selector)
    value, selector = decode(["uint256", "bytes4"], bytes(log["data"]))
    return {
        **base_fields(log),
        "target": topic_to_address(log["topics"][1]),
        "value": value,
        "selector": hex0x(selector),
    }


def decode_logs(logs):
    # sort every log into the right list based on its topic0
    out = {"settlements": [], "trades": [], "interactions": []}
    for log in logs:
        t = "0x" + bytes(log["topics"][0]).hex()
        if t == SETTLEMENT_TOPIC:
            out["settlements"].append(decode_settlement(log))
        elif t == TRADE_TOPIC:
            out["trades"].append(decode_trade(log))
        elif t == INTERACTION_TOPIC:
            out["interactions"].append(decode_interaction(log))
    return out
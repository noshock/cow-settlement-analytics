from eth_abi import encode
from pipeline.decode import decode_trade
from pipeline.fetch import TRADE_TOPIC

OWNER = "0x" + "11" * 20
SELL = "0x" + "22" * 20
BUY = "0x" + "33" * 20


def make_trade_log():
    # data = the non-indexed fields, encoded exactly like the real contract does
    data = encode(
        ["address", "address", "uint256", "uint256", "uint256", "bytes"],
        [SELL, BUY, 1000, 2000, 0, b"\xab" * 56],
    )
    # topics[1] = owner address padded to 32 bytes
    owner_topic = bytes(12) + bytes.fromhex(OWNER[2:])
    return {
        "topics": [bytes.fromhex(TRADE_TOPIC[2:]), owner_topic],
        "data": data,
        "transactionHash": bytes.fromhex("aa" * 32),
        "logIndex": 5,
        "blockNumber": 123,
    }


def test_decode_trade():
    trade = decode_trade(make_trade_log())
    assert trade["owner"] == OWNER
    assert trade["sell_token"] == SELL
    assert trade["buy_token"] == BUY
    assert trade["sell_amount"] == 1000
    assert trade["buy_amount"] == 2000
    assert trade["fee_amount"] == 0
    assert trade["order_uid"] == "0x" + "ab" * 56
    assert trade["log_index"] == 5
    assert trade["block_number"] == 123
import duckdb
from datetime import datetime, timezone
import pandas as pd

SCHEMA = """
CREATE TABLE IF NOT EXISTS settlements (
    tx_hash VARCHAR, log_index INTEGER, block_number BIGINT, block_time TIMESTAMP,
    solver VARCHAR,
    PRIMARY KEY (tx_hash, log_index)
);
CREATE TABLE IF NOT EXISTS trades (
    tx_hash VARCHAR, log_index INTEGER, block_number BIGINT, block_time TIMESTAMP,
    owner VARCHAR, sell_token VARCHAR, buy_token VARCHAR,
    sell_amount VARCHAR, buy_amount VARCHAR,       -- exact uint256 as text
    sell_amount_f DOUBLE, buy_amount_f DOUBLE,     -- float copy for math
    fee_amount VARCHAR, order_uid VARCHAR,
    PRIMARY KEY (tx_hash, log_index)
);
CREATE TABLE IF NOT EXISTS interactions (
    tx_hash VARCHAR, log_index INTEGER, block_number BIGINT,
    target VARCHAR, value VARCHAR, selector VARCHAR,
    PRIMARY KEY (tx_hash, log_index)
);
"""


def connect(path="data/cow.duckdb"):
    import os
    os.makedirs("data", exist_ok=True)
    con = duckdb.connect(path)
    con.execute(SCHEMA)
    return con


def to_time(stamps, block):
    # block timestamp (seconds) -> datetime
    return datetime.fromtimestamp(stamps[block], tz=timezone.utc).replace(tzinfo=None)


def load(con, data, stamps):
    for s in data["settlements"] + data["trades"]:
        s["block_time"] = to_time(stamps, s["block_number"])

    settlements = pd.DataFrame(data["settlements"],
        columns=["tx_hash", "log_index", "block_number", "block_time", "solver"])

    trades = pd.DataFrame(data["trades"])
    if not trades.empty:
        trades["sell_amount_f"] = trades["sell_amount"].astype(float)
        trades["buy_amount_f"] = trades["buy_amount"].astype(float)
        for col in ["sell_amount", "buy_amount", "fee_amount"]:
            trades[col] = trades[col].astype(str)
        trades = trades[["tx_hash", "log_index", "block_number", "block_time", "owner",
                         "sell_token", "buy_token", "sell_amount", "buy_amount",
                         "sell_amount_f", "buy_amount_f", "fee_amount", "order_uid"]]

    interactions = pd.DataFrame(data["interactions"],
        columns=["tx_hash", "log_index", "block_number", "target", "value", "selector"])
    interactions["value"] = interactions["value"].astype(str)

    # insert each whole table in one statement; duplicates are skipped by the primary key
    con.execute("BEGIN")
    try:
        for name, df in [("settlements", settlements), ("trades", trades), ("interactions", interactions)]:
            if not df.empty:
                con.execute(f"INSERT OR IGNORE INTO {name} SELECT * FROM df")
                print(f"  saved {len(df)} rows -> {name}")
        con.execute("COMMIT")
    except Exception:
        con.execute("ROLLBACK")
        raise
import duckdb

con = duckdb.connect("data/cow.duckdb", read_only=True)

checks = {
    # every trade must happen inside a settlement transaction
    "trades with no settlement in same tx": """
        SELECT COUNT(*) FROM trades t
        WHERE NOT EXISTS (SELECT 1 FROM settlements s WHERE s.tx_hash = t.tx_hash)
    """,
    # a settlement tx with zero trades would be strange
    "settlement txs with zero trades": """
        SELECT COUNT(*) FROM settlements s
        WHERE NOT EXISTS (SELECT 1 FROM trades t WHERE t.tx_hash = s.tx_hash)
    """,
    # more than one Settlement event in one tx would break our 'one tx = one batch' idea
    "txs with more than one Settlement event": """
        SELECT COUNT(*) FROM (SELECT tx_hash FROM settlements GROUP BY 1 HAVING COUNT(*) > 1)
    """,
    "trades missing block_time": "SELECT COUNT(*) FROM trades WHERE block_time IS NULL",
    "settlements per block (avg)": """
        SELECT ROUND(AVG(n), 2) FROM (SELECT block_number, COUNT(*) n FROM settlements GROUP BY 1)
    """,
        # hours between the first and last settlement that have ZERO settlements
    "hours with no settlements (gaps)": """
        WITH hours AS (
            SELECT UNNEST(range(
                date_trunc('hour', MIN(block_time)),
                date_trunc('hour', MAX(block_time)),
                INTERVAL 1 HOUR
            )) AS hour
            FROM settlements
        )
        SELECT COUNT(*) FROM hours h
        WHERE NOT EXISTS (
            SELECT 1 FROM settlements s
            WHERE date_trunc('hour', s.block_time) = h.hour
        )
    """,
}

for name, sql in checks.items():
    print(f"{name}: {con.execute(sql).fetchone()[0]}")
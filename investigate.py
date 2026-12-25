import duckdb
con = duckdb.connect("data/cow.duckdb", read_only=True)
print(con.execute("""
    SELECT s.block_number, s.tx_hash, s.solver
    FROM settlements s
    WHERE NOT EXISTS (SELECT 1 FROM trades t WHERE t.tx_hash = s.tx_hash)
    ORDER BY 1
""").fetchall())

print(con.execute("""
    SELECT tx_hash, target, selector, COUNT(*)
    FROM interactions
    WHERE tx_hash IN (SELECT s.tx_hash FROM settlements s
                      WHERE NOT EXISTS (SELECT 1 FROM trades t WHERE t.tx_hash = s.tx_hash))
    GROUP BY 1, 2, 3
""").fetchall())
import duckdb

con = duckdb.connect("data/cow.duckdb", read_only=True)
result = con.execute("SELECT COUNT(*) FROM trades WHERE fee_amount != '0'").fetchone()
print("Trades with a non-zero fee:", result[0])
import duckdb

con = duckdb.connect("data/cow.duckdb", read_only=True)

for t in ["settlements", "trades", "interactions"]:
    print(t, con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0])

start, end = con.execute("SELECT MIN(block_time), MAX(block_time) FROM settlements").fetchone()
print("from", start, "to", end)
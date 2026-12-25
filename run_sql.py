import sys
import duckdb

con = duckdb.connect("data/cow.duckdb", read_only=True)
sql = open(sys.argv[1]).read()
print(con.execute(sql).df().to_string(index=False))
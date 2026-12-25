import duckdb
import matplotlib.pyplot as plt

con = duckdb.connect("data/cow.duckdb", read_only=True)

df = con.execute("""
    SELECT date_trunc('hour', block_time) AS hour, COUNT(*) AS settlements
    FROM settlements
    GROUP BY 1
    ORDER BY 1
""").df()

plt.figure(figsize=(10, 4))
plt.bar(df["hour"], df["settlements"], width=0.03)
plt.title("CoW Protocol settlements per hour (Ethereum)")
plt.xlabel("Hour (UTC)")
plt.ylabel("Settlements")
plt.tight_layout()
plt.savefig("output/settlements_per_hour.png", dpi=150)
print("Saved output/settlements_per_hour.png")
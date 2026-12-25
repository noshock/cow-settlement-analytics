-- Solvers ranked by batches won (maintenance batches excluded)
WITH batch AS (
    SELECT
        s.tx_hash,
        s.solver,
        COUNT(t.tx_hash) AS num_trades
    FROM settlements s
    LEFT JOIN trades t ON t.tx_hash = s.tx_hash
    GROUP BY s.tx_hash, s.solver
)
SELECT
    solver,
    COUNT(*)                                        AS batches_won,
    SUM(num_trades)                                 AS trades_settled,
    ROUND(AVG(num_trades), 2)                       AS avg_trades_per_batch,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS pct_of_batches
FROM batch
WHERE num_trades > 0          -- skip maintenance batches (Finding 2)
GROUP BY solver
ORDER BY batches_won DESC
LIMIT 15;
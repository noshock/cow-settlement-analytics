-- For each settlement: how many calls went to OTHER contracts (AMMs, routers)?
WITH batch AS (
    SELECT
        s.tx_hash,
        (SELECT COUNT(*) FROM trades t WHERE t.tx_hash = s.tx_hash) AS num_trades,
        (SELECT COUNT(*) FROM interactions i
          WHERE i.tx_hash = s.tx_hash
            AND i.target != '0x9008d19f58aabd9ed0d60971565aa8510560ab41') AS external_calls
    FROM settlements s
)
SELECT
    COUNT(*)                                                  AS user_batches,
    COUNT(*) FILTER (WHERE external_calls = 0)                AS batches_no_external_calls,
    ROUND(100.0 * COUNT(*) FILTER (WHERE external_calls = 0) / COUNT(*), 1) AS pct_no_external_calls,
    ROUND(AVG(external_calls), 2)                             AS avg_external_calls
FROM batch
WHERE num_trades > 0;   -- skip maintenance batches
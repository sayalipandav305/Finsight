
-- FinSight: Above-Average Return Analysis

SELECT
    i.ticker,
    p.annualized_return_pct

FROM instruments i

JOIN performance_metrics p
    ON i.instrument_id = p.instrument_id

WHERE
    i.instrument_type = 'Stock'
    AND p.annualized_return_pct > (
        SELECT AVG(p2.annualized_return_pct)
        FROM instruments i2
        JOIN performance_metrics p2
            ON i2.instrument_id = p2.instrument_id
        WHERE i2.instrument_type = 'Stock'
    )

ORDER BY p.annualized_return_pct DESC;

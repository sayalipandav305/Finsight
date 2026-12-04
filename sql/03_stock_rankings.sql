
-- FinSight: Stock Rankings Using Window Functions

SELECT
    i.ticker,
    p.total_return_pct,
    r.sharpe_ratio,
    r.annualized_volatility,

    RANK() OVER (
        ORDER BY p.total_return_pct DESC
    ) AS return_rank,

    DENSE_RANK() OVER (
        ORDER BY r.sharpe_ratio DESC
    ) AS sharpe_rank,

    ROW_NUMBER() OVER (
        ORDER BY r.annualized_volatility ASC
    ) AS lowest_volatility_rank

FROM instruments i

JOIN performance_metrics p
    ON i.instrument_id = p.instrument_id

JOIN risk_metrics r
    ON i.instrument_id = r.instrument_id

WHERE i.instrument_type = 'Stock'

ORDER BY return_rank;

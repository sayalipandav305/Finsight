
-- FinSight: Stock Performance Analysis
-- Objective: Compare returns, risk and screening results.

SELECT
    i.ticker,
    i.instrument_type,
    p.total_return_pct,
    p.annualized_return_pct,
    r.annualized_volatility,
    r.sharpe_ratio,
    r.maximum_drawdown,
    r.beta,
    s.screening_category

FROM instruments AS i

INNER JOIN performance_metrics AS p
    ON i.instrument_id = p.instrument_id

INNER JOIN risk_metrics AS r
    ON i.instrument_id = r.instrument_id

INNER JOIN stock_screening AS s
    ON i.instrument_id = s.instrument_id

WHERE i.instrument_type = 'Stock'

ORDER BY p.total_return_pct DESC;

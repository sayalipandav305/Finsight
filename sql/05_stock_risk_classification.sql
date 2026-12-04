
-- FinSight: SQL-Based Risk Classification

SELECT
    i.ticker,
    p.annualized_return_pct,
    r.annualized_volatility,
    r.sharpe_ratio,

    CASE
        WHEN r.annualized_volatility < 0.20
            THEN 'Low Volatility'
        WHEN r.annualized_volatility < 0.25
            THEN 'Moderate Volatility'
        ELSE 'High Volatility'
    END AS volatility_category,

    CASE
        WHEN r.sharpe_ratio >= 0.70
            THEN 'Strong Risk-Adjusted Performance'
        WHEN r.sharpe_ratio >= 0.30
            THEN 'Moderate Risk-Adjusted Performance'
        WHEN r.sharpe_ratio >= 0
            THEN 'Weak Risk-Adjusted Performance'
        ELSE 'Negative Risk-Adjusted Performance'
    END AS performance_category

FROM instruments i

JOIN performance_metrics p
    ON i.instrument_id = p.instrument_id

JOIN risk_metrics r
    ON i.instrument_id = r.instrument_id

WHERE i.instrument_type = 'Stock'

ORDER BY r.sharpe_ratio DESC;

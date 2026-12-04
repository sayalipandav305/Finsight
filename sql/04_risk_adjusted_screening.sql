
-- FinSight: Risk-Adjusted Stock Screening
-- Find stocks with positive returns and better-than-average
-- risk-adjusted performance and volatility.

WITH stock_metrics AS (

    SELECT
        i.ticker,
        p.annualized_return_pct,
        r.sharpe_ratio,
        r.annualized_volatility

    FROM instruments i

    JOIN performance_metrics p
        ON i.instrument_id = p.instrument_id

    JOIN risk_metrics r
        ON i.instrument_id = r.instrument_id

    WHERE i.instrument_type = 'Stock'
),

universe_averages AS (

    SELECT
        AVG(sharpe_ratio) AS avg_sharpe,
        AVG(annualized_volatility) AS avg_volatility

    FROM stock_metrics
)

SELECT
    s.ticker,
    ROUND(s.annualized_return_pct::numeric, 2)
        AS annualized_return_pct,
    ROUND(s.sharpe_ratio::numeric, 4)
        AS sharpe_ratio,
    ROUND(s.annualized_volatility::numeric, 4)
        AS annualized_volatility,
    ROUND(u.avg_sharpe::numeric, 4)
        AS stock_avg_sharpe,
    ROUND(u.avg_volatility::numeric, 4)
        AS stock_avg_volatility

FROM stock_metrics s

CROSS JOIN universe_averages u

WHERE
    s.annualized_return_pct > 0
    AND s.sharpe_ratio > u.avg_sharpe
    AND s.annualized_volatility < u.avg_volatility

ORDER BY s.sharpe_ratio DESC;

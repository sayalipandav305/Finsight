
-- FinSight: Risk and Return Summary

SELECT
    i.instrument_type,
    COUNT(*) AS instrument_count,
    ROUND(AVG(p.total_return_pct)::numeric, 2)
        AS average_total_return_pct,
    ROUND(AVG(r.annualized_volatility)::numeric, 4)
        AS average_annualized_volatility,
    ROUND(AVG(r.sharpe_ratio)::numeric, 4)
        AS average_sharpe_ratio,
    ROUND(AVG(r.maximum_drawdown)::numeric, 4)
        AS average_maximum_drawdown

FROM instruments i

JOIN performance_metrics p
    ON i.instrument_id = p.instrument_id

JOIN risk_metrics r
    ON i.instrument_id = r.instrument_id

GROUP BY i.instrument_type

ORDER BY average_total_return_pct DESC;

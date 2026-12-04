
-- FinSight: Monthly Returns Analysis

WITH monthly_prices AS (

    SELECT
        instrument_id,
        DATE_TRUNC('month', date)::date AS month,
        date,
        adj_close,

        ROW_NUMBER() OVER (
            PARTITION BY
                instrument_id,
                DATE_TRUNC('month', date)
            ORDER BY date DESC
        ) AS month_end_rank

    FROM market_data
),

month_end_prices AS (

    SELECT
        instrument_id,
        month,
        date AS month_end_date,
        adj_close AS month_end_price

    FROM monthly_prices
    WHERE month_end_rank = 1
),

monthly_returns AS (

    SELECT
        instrument_id,
        month,
        month_end_date,
        month_end_price,

        LAG(month_end_price) OVER (
            PARTITION BY instrument_id
            ORDER BY month
        ) AS previous_month_price

    FROM month_end_prices
)

SELECT
    i.ticker,
    m.month,
    m.month_end_date,
    ROUND(m.month_end_price::numeric, 2)
        AS month_end_price,

    ROUND(m.previous_month_price::numeric, 2)
        AS previous_month_price,

    ROUND(
        (
            (m.month_end_price / NULLIF(m.previous_month_price, 0))
            - 1
        )::numeric * 100,
        2
    ) AS monthly_return_pct

FROM monthly_returns m

JOIN instruments i
    ON m.instrument_id = i.instrument_id

WHERE m.previous_month_price IS NOT NULL

ORDER BY i.ticker, m.month;

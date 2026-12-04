# Market Event Investigation

## Purpose
Document extreme daily returns identified during preprocessing.
Events are retained in the source dataset unless a specific
analytical treatment is justified.

| Date | Ticker | Daily Return | Event | Treatment |
|---|---|---:|---|---|
| 2025-10-14 | TMPV.NS | -40.15% | Tata Motors demerger | Flag for adjusted return analysis |
| 2024-06-04 | SBIN.NS | -14.40% | Indian general election result sell-off | Retain |
| 2024-06-04 | LT.NS | -12.67% | Broad market sell-off | Retain; investigate further |
| 2026-01-01 | ITC.NS | -9.71% | Cigarette tax increase concerns | Retain |

## Analytical Decisions

1. Do not automatically delete extreme returns.
2. Distinguish corporate actions from ordinary market movements.
3. Investigate adjusted-price discontinuities.
4. Document any exclusions or adjustments.
5. Compare volatility with and without identified corporate-action
   effects where appropriate.

## Data Source
Yahoo Finance historical market data.
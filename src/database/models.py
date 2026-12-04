
from sqlalchemy import (
    BigInteger,
    Boolean,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    String,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.database.connection import Base


# ============================================================
# 1. INSTRUMENTS
# Master table for 15 stocks and NIFTY 50
# ============================================================

class Instrument(Base):
    __tablename__ = "instruments"

    instrument_id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True
    )
    ticker: Mapped[str] = mapped_column(
        String(30), unique=True, nullable=False, index=True
    )
    instrument_type: Mapped[str] = mapped_column(
        String(30), nullable=False
    )

    market_data = relationship(
        "MarketData", back_populates="instrument"
    )
    performance_metrics = relationship(
        "PerformanceMetric",
        back_populates="instrument",
        uselist=False
    )
    risk_metrics = relationship(
        "RiskMetric",
        back_populates="instrument",
        uselist=False
    )
    stock_screening = relationship(
        "StockScreening",
        back_populates="instrument",
        uselist=False
    )
    cumulative_returns = relationship(
        "CumulativeReturn", back_populates="instrument"
    )
    common_date_performance = relationship(
        "CommonDatePerformance", back_populates="instrument"
    )


# ============================================================
# 2. MARKET DATA
# Stores all 18 columns from cleaned market dataset
# ============================================================

class MarketData(Base):
    __tablename__ = "market_data"

    instrument_id: Mapped[int] = mapped_column(
        ForeignKey("instruments.instrument_id"),
        primary_key=True
    )
    date: Mapped[Date] = mapped_column(
        Date, primary_key=True
    )

    open: Mapped[float] = mapped_column(Float, nullable=False)
    high: Mapped[float] = mapped_column(Float, nullable=False)
    low: Mapped[float] = mapped_column(Float, nullable=False)
    close: Mapped[float] = mapped_column(Float, nullable=False)
    adj_close: Mapped[float] = mapped_column(Float, nullable=False)

    volume: Mapped[int] = mapped_column(
        BigInteger, nullable=False
    )

    source: Mapped[str] = mapped_column(
        String(100), nullable=False
    )
    retrieved_at_utc: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )

    daily_return: Mapped[float | None] = mapped_column(
        Float, nullable=True
    )
    log_return: Mapped[float | None] = mapped_column(
        Float, nullable=True
    )
    sma_20: Mapped[float | None] = mapped_column(
        Float, nullable=True
    )
    sma_50: Mapped[float | None] = mapped_column(
        Float, nullable=True
    )
    volatility_20d: Mapped[float | None] = mapped_column(
        Float, nullable=True
    )
    annualized_volatility_20d: Mapped[float | None] = mapped_column(
        Float, nullable=True
    )
    daily_range: Mapped[float | None] = mapped_column(
        Float, nullable=True
    )
    daily_range_pct: Mapped[float | None] = mapped_column(
        Float, nullable=True
    )

    instrument = relationship(
        "Instrument", back_populates="market_data"
    )

    __table_args__ = (
        Index("ix_market_data_date", "date"),
    )


# ============================================================
# 3. PERFORMANCE METRICS
# Based on stock_performance_summary.csv
# ============================================================

class PerformanceMetric(Base):
    __tablename__ = "performance_metrics"

    instrument_id: Mapped[int] = mapped_column(
        ForeignKey("instruments.instrument_id"),
        primary_key=True
    )

    start_date: Mapped[Date] = mapped_column(Date, nullable=False)
    end_date: Mapped[Date] = mapped_column(Date, nullable=False)
    observations: Mapped[int] = mapped_column(
        Integer, nullable=False
    )

    initial_adj_close: Mapped[float] = mapped_column(
        Float, nullable=False
    )
    final_adj_close: Mapped[float] = mapped_column(
        Float, nullable=False
    )

    total_return_pct: Mapped[float] = mapped_column(
        Float, nullable=False
    )
    annualized_return_pct: Mapped[float] = mapped_column(
        Float, nullable=False
    )

    instrument = relationship(
        "Instrument", back_populates="performance_metrics"
    )


# ============================================================
# 4. RISK METRICS
# Based on risk_metrics_summary.csv
# ============================================================

class RiskMetric(Base):
    __tablename__ = "risk_metrics"

    instrument_id: Mapped[int] = mapped_column(
        ForeignKey("instruments.instrument_id"),
        primary_key=True
    )

    daily_volatility: Mapped[float] = mapped_column(
        Float, nullable=False
    )
    mean_daily_return: Mapped[float] = mapped_column(
        Float, nullable=False
    )
    annualized_volatility: Mapped[float] = mapped_column(
        Float, nullable=False
    )
    annualized_return: Mapped[float] = mapped_column(
        Float, nullable=False
    )
    annualized_excess_return: Mapped[float] = mapped_column(
        Float, nullable=False
    )

    sharpe_ratio: Mapped[float] = mapped_column(
        Float, nullable=False
    )
    maximum_drawdown: Mapped[float] = mapped_column(
        Float, nullable=False
    )
    historical_var_95: Mapped[float] = mapped_column(
        Float, nullable=False
    )
    var_loss_pct: Mapped[float] = mapped_column(
        Float, nullable=False
    )

    beta: Mapped[float | None] = mapped_column(
        Float, nullable=True
    )

    instrument = relationship(
        "Instrument", back_populates="risk_metrics"
    )


# ============================================================
# 5. STOCK SCREENING
# Based on stock_screening_results.csv
# ============================================================

class StockScreening(Base):
    __tablename__ = "stock_screening"

    instrument_id: Mapped[int] = mapped_column(
        ForeignKey("instruments.instrument_id"),
        primary_key=True
    )

    total_return_pct: Mapped[float] = mapped_column(
        Float, nullable=False
    )
    annualized_return_pct: Mapped[float] = mapped_column(
        Float, nullable=False
    )
    annualized_volatility: Mapped[float] = mapped_column(
        Float, nullable=False
    )
    sharpe_ratio: Mapped[float] = mapped_column(
        Float, nullable=False
    )
    maximum_drawdown: Mapped[float] = mapped_column(
        Float, nullable=False
    )
    historical_var_95: Mapped[float] = mapped_column(
        Float, nullable=False
    )
    beta: Mapped[float | None] = mapped_column(
        Float, nullable=True
    )

    strong_risk_adjusted_performer: Mapped[bool] = mapped_column(
        Boolean, nullable=False
    )
    high_growth: Mapped[bool] = mapped_column(
        Boolean, nullable=False
    )
    low_volatility: Mapped[bool] = mapped_column(
        Boolean, nullable=False
    )
    high_risk: Mapped[bool] = mapped_column(
        Boolean, nullable=False
    )
    market_outperformer: Mapped[bool] = mapped_column(
        Boolean, nullable=False
    )
    underperformer: Mapped[bool] = mapped_column(
        Boolean, nullable=False
    )

    screening_category: Mapped[str] = mapped_column(
        String(100), nullable=False
    )

    instrument = relationship(
        "Instrument", back_populates="stock_screening"
    )


# ============================================================
# 6. CUMULATIVE RETURNS
# Based on cumulative_returns.csv
# ============================================================

class CumulativeReturn(Base):
    __tablename__ = "cumulative_returns"

    instrument_id: Mapped[int] = mapped_column(
        ForeignKey("instruments.instrument_id"),
        primary_key=True
    )
    date: Mapped[Date] = mapped_column(
        Date, primary_key=True
    )

    adj_close: Mapped[float] = mapped_column(
        Float, nullable=False
    )
    cumulative_return: Mapped[float] = mapped_column(
        Float, nullable=False
    )
    cumulative_return_pct: Mapped[float] = mapped_column(
        Float, nullable=False
    )
    performance_index: Mapped[float] = mapped_column(
        Float, nullable=False
    )

    instrument = relationship(
        "Instrument", back_populates="cumulative_returns"
    )


# ============================================================
# 7. COMMON DATE PERFORMANCE
# Based on common_date_performance.csv
# ============================================================

class CommonDatePerformance(Base):
    __tablename__ = "common_date_performance"

    instrument_id: Mapped[int] = mapped_column(
        ForeignKey("instruments.instrument_id"),
        primary_key=True
    )
    date: Mapped[Date] = mapped_column(
        Date, primary_key=True
    )

    adj_close: Mapped[float] = mapped_column(
        Float, nullable=False
    )
    cumulative_return: Mapped[float] = mapped_column(
        Float, nullable=False
    )
    cumulative_return_pct: Mapped[float] = mapped_column(
        Float, nullable=False
    )
    performance_index: Mapped[float] = mapped_column(
        Float, nullable=False
    )
    common_performance_index: Mapped[float] = mapped_column(
        Float, nullable=False
    )

    instrument = relationship(
        "Instrument", back_populates="common_date_performance"
    )

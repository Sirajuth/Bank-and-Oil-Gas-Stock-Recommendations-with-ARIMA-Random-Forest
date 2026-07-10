import numpy as np
import pandas as pd


# ==========================================
# UTILITY: NORMALIZE DATAFRAME STRUCTURE
# ==========================================
def normalize_df_structure(df: pd.DataFrame) -> pd.DataFrame:

    df = df.copy()

    # jika ticker ada di index -> keluarkan
    if "Ticker" not in df.columns and "Ticker" in df.index.names:
        df = df.reset_index()

    # reset index supaya bersih
    df = df.reset_index(drop=True)

    # pastikan ticker ada
    if "Ticker" not in df.columns:
        raise ValueError("Ticker column missing")

    df["Ticker"] = df["Ticker"].astype(str)

    return df


# ==========================================
# TECHNICAL FEATURE ENGINE
# ==========================================
def generate_technical(df: pd.DataFrame) -> pd.DataFrame:

    df = normalize_df_structure(df)

    print("DEBUG COLS:", df.columns)
    print("DEBUG INDEX:", df.index.names)

    # =====================
    # VALIDASI KOLUMN
    # =====================

    required_cols = [
        "Ticker","Date","Open","High","Low","Close","Volume"
    ]

    for col in required_cols:
        if col not in df.columns:
            raise ValueError(f"Missing column: {col}")

    # =====================
    # FORMAT DATA
    # =====================

    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")

    for col in ["Open","High","Low","Close","Volume"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.dropna(subset=["Ticker","Date"])

    df = df.sort_values(["Ticker","Date"]).reset_index(drop=True)

    # =====================
    # INDICATOR FUNCTION
    # =====================

    def calculate_all_indicators(group):

        group = group.copy()
        group = group.sort_values("Date")

        ticker_val = group["Ticker"].iloc[0]

        price = group["Close"].astype(float).fillna(0)

        # =====================
        # MOVING AVERAGE
        # =====================

        group["MA20"] = price.rolling(20, min_periods=1).mean()
        group["EMA20"] = price.ewm(span=20, adjust=False, min_periods=1).mean()
        group["Price_MA20_Distance"] = price - group["MA20"]

        # =====================
        # RSI
        # =====================

        delta = price.diff()

        up = delta.clip(lower=0)
        down = -delta.clip(upper=0)

        roll_up = up.rolling(14, min_periods=1).mean()
        roll_down = down.rolling(14, min_periods=1).mean().replace(0, np.nan)

        RS = roll_up / roll_down

        group["RSI14"] = 100 - (100 / (1 + RS))

        # =====================
        # MACD
        # =====================

        ema12 = price.ewm(span=12, adjust=False, min_periods=1).mean()
        ema26 = price.ewm(span=26, adjust=False, min_periods=1).mean()

        group["MACD"] = ema12 - ema26

        group["MACD_Hist"] = group["MACD"] - group["MACD"].ewm(
            span=9,
            adjust=False,
            min_periods=1
        ).mean()

        # =====================
        # VOLATILITY
        # =====================

        group["Rolling_Std20"] = price.rolling(20, min_periods=1).std().fillna(0)

        group["ATR"] = (
            price.rolling(14, min_periods=1).max()
            - price.rolling(14, min_periods=1).min()
        )

        # =====================
        # VWMA proxy
        # =====================

        vol = price.diff().abs()

        group["VWMA"] = vol.rolling(20, min_periods=1).mean()

        # =====================
        # LOG RETURN
        # =====================

        group["Log_Return"] = np.log(
            price.replace(0,1) / price.shift(1).replace(0,1)
        ).fillna(0)

        group["Volatility_Regime"] = (
            group["Log_Return"]
            .rolling(20, min_periods=1)
            .std()
            .fillna(0)
        )

        # =====================
        # TREND
        # =====================

        group["MA20_Slope"] = group["MA20"].diff(5).fillna(0)

        # =====================
        # MOMENTUM
        # =====================

        group["Momentum_5"] = price.pct_change(5).fillna(0)
        group["Momentum_10"] = price.pct_change(10).fillna(0)
        group["Momentum_20"] = price.pct_change(20).fillna(0)
        group["Momentum_60"] = price.pct_change(60).fillna(0)

        # =====================
        # DISTRIBUTION
        # =====================

        group["Return_Skew20"] = (
            group["Log_Return"]
            .rolling(20, min_periods=1)
            .skew()
            .fillna(0)
        )

        rolling_min = price.rolling(20, min_periods=1).min()
        rolling_max = price.rolling(20, min_periods=1).max()

        group["Range_Position"] = (
            (price - rolling_min)
            / (rolling_max - rolling_min).replace(0,1)
        ).fillna(0)

        # =====================
        # VOL SHOCK
        # =====================

        group["Vol_Shock"] = (
            group["Rolling_Std20"]
            / group["Rolling_Std20"]
            .rolling(60, min_periods=1)
            .mean()
            .replace(0,1)
        ).fillna(0)

        # =====================
        # LAG RETURNS
        # =====================

        for lag in [1,2,3,5,10]:

            group[f"Ret_{lag}"] = (
                group["Log_Return"]
                .shift(lag)
                .fillna(0)
            )

        # =====================
        # MOMENTUM LOG
        # =====================

        for period in [3,7,14]:

            group[f"Momentum_Log_{period}"] = (
                group["Log_Return"]
                .rolling(period, min_periods=1)
                .sum()
                .fillna(0)
            )

        # =====================
        # MEAN REVERSION
        # =====================

        rolling_mean20 = (
            group["Log_Return"]
            .rolling(20, min_periods=1)
            .mean()
        )

        rolling_std20 = (
            group["Log_Return"]
            .rolling(20, min_periods=1)
            .std()
            .replace(0,1)
        )

        group["Return_Z20"] = (
            (group["Log_Return"] - rolling_mean20)
            / rolling_std20
        ).fillna(0)

        # =====================
        # VOL RATIO
        # =====================

        vol5 = (
            group["Log_Return"]
            .rolling(5, min_periods=1)
            .std()
            .replace(0,1)
        )

        vol20 = (
            group["Log_Return"]
            .rolling(20, min_periods=1)
            .std()
            .replace(0,1)
        )

        group["Vol_Ratio_5_20"] = (vol5 / vol20).fillna(0)

        # =====================
        # ACCELERATION
        # =====================

        group["Momentum_Acceleration"] = (
            group["Momentum_10"]
            - group["Momentum_20"]
        ).fillna(0)

        group["Price_vs_EMA"] = (price - group["EMA20"]).fillna(0)

        # =====================
        # RANGE COMPRESSION
        # =====================

        group["range_10"] = (
            price.rolling(10, min_periods=1).max()
            - price.rolling(10, min_periods=1).min()
        )

        group["range_50"] = (
            price.rolling(50, min_periods=1).max()
            - price.rolling(50, min_periods=1).min()
        )

        # =====================
        # TREND CONSISTENCY
        # =====================

        up_days = (
            (group["Log_Return"] > 0)
            .rolling(10, min_periods=1)
            .sum()
        )

        group["Trend_Consistency_10"] = (up_days / 10).fillna(0)

        group["Ticker"] = ticker_val

        return group

    # =====================
    # APPLY PER TICKER
    # =====================

    result = []

    for ticker, group in df.groupby("Ticker", as_index=False):

        try:

            g = calculate_all_indicators(group)

            g["Ticker"] = ticker

            result.append(g)

        except Exception as e:

            print("ERROR TICKER:", ticker, e)

    if len(result) == 0:
        raise ValueError("No ticker processed")

    df = pd.concat(result, ignore_index=True)

    df.replace([np.inf,-np.inf],0,inplace=True)
    df.fillna(0,inplace=True)

    df = normalize_df_structure(df)

    return df
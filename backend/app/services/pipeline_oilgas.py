import pandas as pd
from pathlib import Path

from app.services.technical_engine import generate_technical
from app.services.fundamental_engine import merge_fundamental
from app.services.arima_engine import generate_arima


BASE_DIR = Path(__file__).resolve().parent.parent
HISTORY_DIR = BASE_DIR / "storage" / "history"


def normalize(df):

    df = df.copy()

    if "Ticker" not in df.columns and "Ticker" in df.index.names:
        df = df.reset_index()

    df = df.reset_index(drop=True)

    df["Ticker"] = df["Ticker"].astype(str)

    return df


def run_pipeline_oilgas(mode="predict"):

    price_path = HISTORY_DIR / "oilgas_price_history.csv"

    df = pd.read_csv(price_path)

    print("STEP1 PRICE columns =", df.columns)

    required_cols = [
        "Ticker","Date","Open","High","Low","Close","Volume"
    ]

    missing = [c for c in required_cols if c not in df.columns]

    if missing:
        raise ValueError(f"Missing columns in price history: {missing}")

    df["Ticker"] = df["Ticker"].astype(str)
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")

    df = df.sort_values(["Ticker","Date"]).reset_index(drop=True)

    df = normalize(df)

    # =====================
    # TECHNICAL
    # =====================

    try:

        df = generate_technical(df)

        df = normalize(df)

    except Exception as e:

        print("ERROR generate_technical:", e)

        raise

    print("STEP2 TECH SHAPE:", df.shape)

    # =====================
    # FUNDAMENTAL
    # =====================

    try:

        df = merge_fundamental(df, "oilgas")

        df = normalize(df)

    except Exception as e:

        print("ERROR FUNDAMENTAL:", e)

        raise

    print("STEP3 FUND SHAPE:", df.shape)

    # =====================
    # ARIMA
    # =====================

    try:

        arima_cache = pd.read_parquet(BASE_DIR / "cache/arima_features.parquet")

        df = df.merge(
            arima_cache,
            on=["Ticker", "Date"],
            how="left"
        )

        df = normalize(df)

    except Exception as e:

        print("ERROR ARIMA:", e)

        raise

    print("STEP4 ARIMA SHAPE:", df.shape)

    # =====================
    # MODE CONTROL
    # =====================

    if mode == "predict":

        latest = df.groupby("Ticker").tail(1)

        return latest

    elif mode == "backtest":

        return df

    else:

        raise ValueError("mode must be 'predict' or 'backtest'")
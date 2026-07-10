from fastapi import APIRouter, HTTPException
import pandas as pd
from datetime import timedelta
from pathlib import Path
import yfinance as yf
import os

router = APIRouter()

BASE_DIR = Path(__file__).resolve().parent.parent

UPLOAD_DIR = BASE_DIR / "storage" / "uploads"
HISTORY_DIR = BASE_DIR / "storage" / "history"


def get_latest_market_date(ticker: str):
    data = yf.download(
        ticker,
        period="7d",
        progress=False
    )

    if data.empty:
        return None

    data = data.reset_index()
    return pd.to_datetime(data["Date"].max())


@router.post("/update_price_data")
async def update_price_data(sector: str):

    if sector not in ["bank", "oilgas"]:
        raise HTTPException(status_code=400, detail="Sector not supported")

    latest_path = UPLOAD_DIR / f"{sector}_price_latest.csv"
    history_path = HISTORY_DIR / f"{sector}_price_history.csv"

    if not latest_path.exists():
        raise HTTPException(status_code=400, detail="Latest price file not found")

    # ==========================
    # Load dataset
    # ==========================
    df = pd.read_csv(latest_path)

    if "Ticker" not in df.columns or "Date" not in df.columns:
        raise HTTPException(status_code=400, detail="Invalid dataset format")

    df["Ticker"] = df["Ticker"].astype(str)
    df["Date"] = pd.to_datetime(df["Date"])

    tickers = df["Ticker"].unique()
    last_date = df["Date"].max()

    # ==========================
    # Ambil last trading day market
    # ==========================
    market_dates = []

    for ticker in tickers:
        d = get_latest_market_date(ticker)
        if d is not None:
            market_dates.append(d)

    if len(market_dates) == 0:
        return {"message": "Data harga Saham tidak tersedia"}

    market_last_date = max(market_dates)

    print("LAST DATE DATASET :", last_date)
    print("MARKET LAST DATE :", market_last_date)

    if last_date >= market_last_date:
        return {"message": "data sudah terbaru"}

    start = last_date + timedelta(days=1)
    end = market_last_date

    print("START :", start)
    print("END :", end)

    new_rows = []

    # ==========================
    # LOOP PER TICKER + PER HARI
    # ==========================
    for ticker in tickers:

        current_date = start

        try:
            while current_date <= end:

                next_date = current_date + timedelta(days=1)

                data = yf.download(
                    ticker,
                    start=current_date,
                    end=next_date,
                    progress=False
                )

                if not data.empty:

                    data = data.reset_index()

                    # 🔥 WAJIB: handle MultiIndex
                    if isinstance(data.columns, pd.MultiIndex):
                        data.columns = [col[0] for col in data.columns]

                    for _, row in data.iterrows():
                        new_rows.append({
                            "Ticker": ticker,
                            "Date": pd.to_datetime(row["Date"]),
                            "Open": float(row["Open"]),
                            "High": float(row["High"]),
                            "Low": float(row["Low"]),
                            "Close": float(row["Close"]),
                            "Volume": int(row["Volume"])
                        })

                print(f"{ticker} | {current_date.date()} | rows: {len(data)}")

                current_date = next_date

        except Exception as e:
            print(f"ERROR {ticker}:", e)
            continue

    # ==========================
    # Jika kosong
    # ==========================
    if len(new_rows) == 0:
        return {"message": "tidak ada data harga saham terbaru"}

    new_df = pd.DataFrame(new_rows)

    new_df["Date"] = pd.to_datetime(new_df["Date"])
    new_df["Ticker"] = new_df["Ticker"].astype(str)

    # ==========================
    # Merge
    # ==========================
    full_df = pd.concat([df, new_df], ignore_index=True)
    full_df = full_df.drop_duplicates(subset=["Ticker", "Date"])
    full_df = full_df.sort_values(["Date", "Ticker"])

    temp_path = str(latest_path) + ".tmp"

    full_df.to_csv(temp_path, index=False)

    os.replace(temp_path, latest_path)  # 🔥 atomic write
   
    # ==========================
    # History update
    # ==========================
    if history_path.exists():

        history_df = pd.read_csv(history_path)

        history_df["Ticker"] = history_df["Ticker"].astype(str)
        history_df["Date"] = pd.to_datetime(history_df["Date"])

        history_df = pd.concat([history_df, new_df], ignore_index=True)
        history_df = history_df.drop_duplicates(subset=["Ticker", "Date"])
        history_df = history_df.sort_values(["Date", "Ticker"])

        history_df.to_csv(history_path, index=False)

    else:
        full_df.to_csv(history_path, index=False)

    return {
        "message": "Data Harga Saham Updated",
        "last_market_date": str(market_last_date.date())
    }
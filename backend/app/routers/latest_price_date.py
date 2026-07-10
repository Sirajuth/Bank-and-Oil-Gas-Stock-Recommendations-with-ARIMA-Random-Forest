from fastapi import APIRouter, HTTPException
import pandas as pd
from pathlib import Path

router = APIRouter()

BASE_DIR = Path(__file__).resolve().parent.parent
HISTORY_DIR = BASE_DIR / "storage" / "history"


@router.get("/latest_price_date")
def latest_price_date(sector: str):

    if sector not in ["bank", "oilgas"]:
        raise HTTPException(
            status_code=400,
            detail="Sector not supported"
        )

    try:
        history_path = HISTORY_DIR / f"{sector}_price_history.csv"
        hist = pd.read_csv(history_path)

        if hist.empty:
            raise HTTPException(
                status_code=404,
                detail="History dataset is empty"
            )

        # Ambil tanggal terakhir
        hist["Date"] = pd.to_datetime(hist["Date"])
        last_date = hist["Date"].max()

        # Ambil ticker unik untuk info tambahan
        tickers_count = hist["Ticker"].nunique()

        # Ambil harga terakhir tiap ticker (opsional)
        last_prices = hist[hist["Date"] == last_date][["Ticker", "Close"]].to_dict(orient="records")

        return {
            "sector": sector,
            "last_date": str(last_date.date()),
            "tickers_count": tickers_count,
            "last_prices": last_prices
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )
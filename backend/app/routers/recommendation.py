from fastapi import APIRouter, HTTPException
import pandas as pd
import numpy as np
from pathlib import Path

from app.services.decision_engine import run_prediction
from app.services.arima_engine import generate_arima

router = APIRouter()

BASE_DIR = Path(__file__).resolve().parent.parent
HISTORY_DIR = BASE_DIR / "storage" / "history"


@router.get("/recommendations")
def recommendations(sector: str):

    if sector not in ["bank", "oilgas"]:
        raise HTTPException(
            status_code=400,
            detail="Sector not supported"
        )

    try:
        # ===============================
        # Ambil prediction terbaru
        # ===============================
        df = run_prediction(sector)

        # ===============================
        # Generate ARIMA forecast H7 per ticker
        # ===============================
        forecast_list = []

        for ticker in df["Ticker"]:
            history_path = HISTORY_DIR / f"{sector}_price_history.csv"
            hist = pd.read_csv(history_path)
            hist = hist[hist["Ticker"] == ticker]

            if hist.empty:
                forecast_price = np.nan
            else:
                arima_df = generate_arima(hist)
                forecast_price = arima_df["ARIMA_Forecast_H7"].iloc[-1]

            forecast_list.append(forecast_price)

        df["ARIMA_Forecast_H7"] = forecast_list

        # ===============================
        # Hitung predicted return & confidence
        # ===============================
        df["predicted_return"] = (df["ARIMA_Forecast_H7"] - df["Close"]) / df["Close"]
        df["confidence"] = (df["prob_up"] - df["prob_down"]).abs()

        # === Ganti inf dengan 0, biarkan NaN tetap terlihat untuk debugging
        df = df.replace([np.inf, -np.inf], 0)

        # ===============================
        # Ranking berdasarkan confidence
        # ===============================
        df = df.sort_values("confidence", ascending=False)

        return df[
            [
                "Ticker",
                "Close",
                "ARIMA_Forecast_H7",
                "prob_up",
                "prob_down",
                "confidence",
                "signal",
                "predicted_return",
            ]
        ].to_dict(orient="records")

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )
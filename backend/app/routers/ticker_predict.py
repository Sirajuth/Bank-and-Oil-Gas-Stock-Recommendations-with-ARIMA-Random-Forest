from fastapi import APIRouter, HTTPException
import pandas as pd
from pathlib import Path

from app.services.decision_engine import run_prediction
from app.services.arima_engine import generate_arima

router = APIRouter()

BASE_DIR = Path(__file__).resolve().parent.parent
HISTORY_DIR = BASE_DIR / "storage" / "history"


@router.get("/predict_ticker")
def predict_ticker(sector: str, ticker: str):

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

        row = df[df["Ticker"] == ticker]

        if row.empty:
            raise HTTPException(
                status_code=404,
                detail="Ticker not found"
            )

        row = row.iloc[0]

        # ===============================
        # Load history ticker
        # ===============================

        history_path = HISTORY_DIR / f"{sector}_price_history.csv"

        hist = pd.read_csv(history_path)

        hist = hist[hist["Ticker"] == ticker]

        if hist.empty:
            raise HTTPException(
                status_code=404,
                detail="History not found"
            )

        # ===============================
        # Generate ARIMA forecast
        # ===============================

        arima_df = generate_arima(hist)

        forecast_price = float(arima_df["ARIMA_Forecast_H7"].iloc[-1])

        last_price = hist["Close"].iloc[-1]

        predicted_return = (forecast_price / last_price) - 1

                # ===============================
        # Build price chart (H+1 sampai H+7)
        # ===============================

        price_chart = []

        price_chart.append({
            "date": "Today",
            "actual": float(last_price)
        })

        # buat curve menuju H+7
        for i in range(1, 8):

            step_price = last_price + (forecast_price - last_price) * (i / 7)

            price_chart.append({
                "date": f"H+{i}",
                "predicted": float(step_price)
            })
                
        # ===============================
        # Response
        # ===============================

        return {

            "ticker": ticker,

            "date": str(row["Date"]),

            "close_price": float(row["Close"]),

            "prob_up": float(row["prob_up"]),

            "prob_down": float(row["prob_down"]),

            "recommendation": row["signal"],

            "predicted_return": float(predicted_return),

            "forecast_price_h7": forecast_price,
            
            "price_chart": price_chart

        }

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )
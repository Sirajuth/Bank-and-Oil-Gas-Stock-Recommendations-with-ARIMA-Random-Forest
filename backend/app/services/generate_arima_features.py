import pandas as pd
from pathlib import Path
from app.services.arima_engine import generate_arima

BASE_DIR = Path(__file__).resolve().parent.parent

def load_and_generate_arima(sector: str) -> pd.DataFrame:
    """
    Load technical + fundamental dataset berdasarkan sektor, 
    merge, lalu generate ARIMA features.
    """
    # validasi sektor
    if sector not in ["bank", "oilgas"]:
        raise ValueError(f"Sector '{sector}' not supported")

    tech_path = BASE_DIR / "storage" / "history" / f"{sector}_price.csv"
    fund_path = BASE_DIR / "storage" / "history" / f"{sector}_fundamental.csv"

    # load dataset
    tech_df = pd.read_csv(tech_path)
    fund_df = pd.read_csv(fund_path)

    # merge teknikal + fundamental
    df = tech_df.merge(fund_df, on=["Ticker", "Date"], how="left")

    # generate arima features
    arima_df = generate_arima(df)

    return arima_df
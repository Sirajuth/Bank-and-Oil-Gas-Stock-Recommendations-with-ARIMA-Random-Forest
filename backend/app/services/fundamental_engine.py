import pandas as pd
import numpy as np
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
HISTORY_DIR = BASE_DIR / "storage" / "history"

COLUMN_MAPPING = {
    "ticker": "Ticker",
    "date": "Date",
    "laba_bersih": "Net_Income",
    "total_aset": "Total_Assets",
    "ekuitas": "Equity",
    "total_liabilitas": "Total_Liabilities",
    "jml_saham_beredar": "Shares_Outstanding",
    "harga_saham": "Price_At_Report"
}


def merge_fundamental(df_teknikal: pd.DataFrame, sector: str):

    fund_history_path = HISTORY_DIR / f"{sector}_fundamental_history.csv"

    fund_raw = pd.read_csv(fund_history_path)

    fund_raw.rename(columns=COLUMN_MAPPING, inplace=True)

    fund_raw["Ticker"] = fund_raw["Ticker"].astype(str)
    fund_raw["Date"] = pd.to_datetime(fund_raw["Date"])

    numeric_cols = [
        "Net_Income",
        "Total_Assets",
        "Equity",
        "Total_Liabilities",
        "Shares_Outstanding",
        "Price_At_Report"
    ]

    for c in numeric_cols:
        fund_raw[c] = pd.to_numeric(fund_raw[c], errors="coerce")

    fund_raw = fund_raw.sort_values(["Ticker", "Date"]).reset_index(drop=True)

    month = fund_raw["Date"].dt.month

    fund_raw["Factor"] = np.where(
        month <= 3, 4.0,
        np.where(month <= 6, 2.0,
        np.where(month <= 9, 1.33, 1.0))
    )

    fund_raw["ROA"] = (fund_raw["Net_Income"] * fund_raw["Factor"]) / fund_raw["Total_Assets"]
    fund_raw["ROE"] = (fund_raw["Net_Income"] * fund_raw["Factor"]) / fund_raw["Equity"]
    fund_raw["DER"] = fund_raw["Total_Liabilities"] / fund_raw["Equity"]
    fund_raw["EPS"] = (fund_raw["Net_Income"] * fund_raw["Factor"]) / fund_raw["Shares_Outstanding"]
    fund_raw["PER"] = fund_raw["Price_At_Report"] / fund_raw["EPS"]

    fund_raw["EPS_Growth"] = fund_raw.groupby("Ticker")["EPS"].pct_change()

    fund_raw = fund_raw.replace([np.inf, -np.inf], np.nan).fillna(0)

    fund_processed = fund_raw[
        ["Ticker","Date","ROA","ROE","DER","PER","EPS","EPS_Growth"]
    ]

    # pastikan dtype sama
    df_teknikal["Ticker"] = df_teknikal["Ticker"].astype(str)
    fund_processed["Ticker"] = fund_processed["Ticker"].astype(str)
    df_teknikal["Date"] = pd.to_datetime(df_teknikal["Date"])
    fund_processed["Date"] = pd.to_datetime(fund_processed["Date"])

    # SORT UNTUK MERGE_ASOF (WAJIB DATE DULU)
    df_teknikal = df_teknikal.sort_values(["Date","Ticker"]).reset_index(drop=True)
    fund_processed = fund_processed.sort_values(["Date","Ticker"]).reset_index(drop=True)

    df = pd.merge_asof(
        df_teknikal,
        fund_processed,
        on="Date",
        by="Ticker",
        direction="backward"
    )

    fund_cols = ["ROA","ROE","DER","PER","EPS","EPS_Growth"]

    df = df.sort_values(["Ticker","Date"]).reset_index(drop=True)

    df[fund_cols] = df.groupby("Ticker")[fund_cols].ffill()

    df[fund_cols] = df[fund_cols].fillna(0)

    return df
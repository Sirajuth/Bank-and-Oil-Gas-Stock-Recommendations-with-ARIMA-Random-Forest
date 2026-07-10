from fastapi import APIRouter, UploadFile, File, HTTPException
import pandas as pd
from pathlib import Path

router = APIRouter()

BASE_DIR = Path(__file__).resolve().parent.parent

UPLOAD_DIR = BASE_DIR / "storage" / "uploads"
HISTORY_DIR = BASE_DIR / "storage" / "history"

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
HISTORY_DIR.mkdir(parents=True, exist_ok=True)


REQUIRED_FUND_COLUMNS = [
    "Ticker",
    "Date",
    "Net_Income",
    "Total_Assets",
    "Equity",
    "Total_Liabilities",
    "Shares_Outstanding",
    "Price_At_Report"
]


def validate_columns(df: pd.DataFrame, required_cols: list):

    missing = [c for c in required_cols if c not in df.columns]

    if missing:
        raise HTTPException(
            status_code=400,
            detail=f"Missing columns: {missing}"
        )


def append_history(history_path: Path, new_df: pd.DataFrame):

    if history_path.exists():

        old_df = pd.read_csv(history_path)

        if "Date" in old_df.columns:
            old_df["Date"] = pd.to_datetime(old_df["Date"])

        if "Date" in new_df.columns:
            new_df["Date"] = pd.to_datetime(new_df["Date"])

        df = pd.concat([old_df, new_df], ignore_index=True)

        df = df.drop_duplicates(subset=["Ticker", "Date"])

    else:

        if "Date" in new_df.columns:
            new_df["Date"] = pd.to_datetime(new_df["Date"])

        df = new_df.copy()

    df = df.sort_values(["Date", "Ticker"]).reset_index(drop=True)

    df.to_csv(history_path, index=False)


@router.post("/upload")
async def upload_fundamental(
    sector: str,
    file: UploadFile = File(...)
):

    if sector not in ["bank", "oilgas"]:
        raise HTTPException(status_code=400, detail="Sector not supported")

    fund_latest_path = UPLOAD_DIR / f"{sector}_fundamental_latest.csv"
    fund_history_path = HISTORY_DIR / f"{sector}_fundamental_history.csv"

    fund_df = pd.read_csv(file.file)

    fund_df = fund_df.rename(columns={
        "ticker": "Ticker",
        "date": "Date",
        "laba_bersih": "Net_Income",
        "total_aset": "Total_Assets",
        "ekuitas": "Equity",
        "total_liabilitas": "Total_Liabilities",
        "jml_saham_beredar": "Shares_Outstanding",
        "harga_saham": "Price_At_Report"
    })

    validate_columns(fund_df, REQUIRED_FUND_COLUMNS)

    fund_df["Date"] = pd.to_datetime(fund_df["Date"])

    fund_df.to_csv(fund_latest_path, index=False)

    append_history(fund_history_path, fund_df)

    return {
        "message": f"{sector} fundamental uploaded and history updated"
    }
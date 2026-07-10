import pandas as pd
from pathlib import Path
from ..core.model_loader import model_loader
from .backtest_engine import run_rotational_backtest

BASE_DIR = Path(__file__).resolve().parent.parent
TRAINING_DIR = BASE_DIR / "storage" / "training"

def run_training_backtest(df, sector, capital):
    # 1. LOAD DATA & CLEANING
    dataset_path = TRAINING_DIR / f"{sector}_oos_dataset.csv"
    df = pd.read_csv(dataset_path)
    
    # Pastikan format Date bener-bener datetime
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
    
    # LOAD MODEL
    model, features, model_package = model_loader(sector)
    split_date = pd.to_datetime(model_package.get("split_date"))

    if split_date is None:
        raise ValueError("split_date not found inside model_package")

    # 2. FILTER OOS & SORTING (CRITICAL: Biar sinkron ama urutan Colab)
    df = df[df["Date"] > split_date].copy()
    
    # Urutkan berdasarkan Tanggal lalu Ticker agar index predict_proba nggak geser
    df = df.sort_values(["Date", "Ticker"]).reset_index(drop=True)
    
    # FITUR PENDUKUNG: Bersihkan NaN di fitur agar predict_proba nggak ngaco
    df[features] = df[features].fillna(0)

    print("MODEL SPLIT DATE:", split_date)
    print("OOS DATA ROWS:", len(df))

    # 3. MODEL PREDICTION
    X_test = df[features]
    prob = model.predict_proba(X_test)[:, 1]

    df["Prob_Up"] = prob
    # Pastikan casting ke int agar filter di engine (== 1) akurat
    df["Final_Signal"] = (prob > 0.50).astype(int)
    
    print("TOTAL BUY SIGNALS FOUND:", df["Final_Signal"].sum())

    # 4. RUN BACKTEST
    # Hasil df disini sudah terurut, bersih, dan punya sinyal yang bener
    result = run_rotational_backtest(
        df,
        sector,
        capital
    )

    return result
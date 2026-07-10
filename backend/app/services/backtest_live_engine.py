import pandas as pd

from ..core.model_loader import model_loader
from .backtest_engine import run_rotational_backtest
from .pipeline_bank import run_pipeline_bank
from .pipeline_oilgas import run_pipeline_oilgas


PIPELINE_MAP = {
    "bank": run_pipeline_bank,
    "oilgas": run_pipeline_oilgas
}


def run_live_backtest(df=None, sector=None, capital=100000000, start_date="2026-01-02", end_date=None):

    if sector not in PIPELINE_MAP:
        raise ValueError(f"Sector '{sector}' not supported")

    # =========================================
    # 1️⃣ Jalankan pipeline
    # =========================================
    if df is None:
        df = PIPELINE_MAP[sector](mode="backtest")

    # ===============================
    # FILTER BACKTEST DATE RANGE
    # ===============================

    df["Date"] = pd.to_datetime(df["Date"])

    if start_date is not None:
        start_date = pd.to_datetime(start_date)
        df = df[df["Date"] >= start_date]

    if end_date is not None:
        end_date = pd.to_datetime(end_date)
        df = df[df["Date"] <= end_date]

    print("BACKTEST RANGE:", df["Date"].min(), "->", df["Date"].max())
    print("TOTAL ROWS:", len(df))
    print("UNIQUE DAYS:", df["Date"].nunique())
    # =========================================
    # 2️⃣ Load model
    # =========================================
    model, feature_list, model_package = model_loader(sector)

    # =========================================
    # 3️⃣ Fix suffix merge (_x, _y)
    # =========================================
    rename_map = {}

    for col in df.columns:
        if col.endswith("_x"):
            base = col.replace("_x", "")
            rename_map[col] = base
        elif col.endswith("_y"):
            base = col.replace("_y", "")
            if base not in df.columns:
                rename_map[col] = base

    df = df.rename(columns=rename_map)

    # =========================================
    # 4️⃣ Remove duplicate columns
    # =========================================
    df = df.loc[:, ~df.columns.duplicated()]

    # =========================================
    # 5️⃣ Pastikan Close ada
    # =========================================
    if "Close" not in df.columns:

        if "Close_x" in df.columns:
            df["Close"] = df["Close_x"]

        elif "Close_y" in df.columns:
            df["Close"] = df["Close_y"]

        else:
            raise ValueError("Close column not found after merge")

    # =========================================
    # 6️⃣ Pastikan semua feature ada
    # =========================================
    for f in feature_list:
        if f not in df.columns:
            df[f] = 0

    # =========================================
    # 7️⃣ Build feature matrix (STRICT)
    # =========================================

    # Paksa urutan feature identik dengan training
    X = df.reindex(columns=feature_list)

    # Convert semua ke numeric
    X = X.apply(pd.to_numeric, errors="coerce")

    # Isi NaN
    X = X.fillna(0)

    # Hapus duplicate kolom jika ada
    X = X.loc[:, ~X.columns.duplicated()]

    # Final reorder
    X = X[feature_list]

    # =========================================
    # 8️⃣ Debug info
    # =========================================
    print("MODEL FEATURE COUNT:", len(feature_list))
    print("X FEATURE COUNT:", len(X.columns))
    print("FIRST FEATURES:", X.columns[:5].tolist())
    print("DTYPES:", X.dtypes.unique())

    if list(X.columns) != list(feature_list):
        raise ValueError("Feature order mismatch with model training")

    # =========================================
    # 9️⃣ Predict probability
    # =========================================
    probs = model.predict_proba(X)

    df["prob_down"] = probs[:, 0]
    df["prob_up"] = probs[:, 1]

    # =========================================
    # 🔟 Decision Threshold
    # =========================================
    upper = model_package.get("upper", 0.65)
    lower = model_package.get("lower", 0.35)
    gap_threshold = model_package.get("confidence_gap", 0.01)

    def map_signal(p_up, p_down):

        gap = abs(p_up - p_down)

        # confidence kecil → HOLD
        if gap < gap_threshold:
            return "HOLD"

        if p_up > upper:
            return "BUY"

        elif p_up < lower:
            return "SELL"

        return "HOLD"

    df["signal"] = df.apply(
        lambda r: map_signal(r["prob_up"], r["prob_down"]),
        axis=1
    )

    # =========================================
    # 1️⃣1️⃣ Format backtest input
    # =========================================
    df["Prob_Up"] = df["prob_up"]

    df["Final_Signal"] = df["signal"].map({
        "BUY": 1,
        "SELL": -1,
        "HOLD": 0
    })

    # =========================================
    # 1️⃣2️⃣ Jalankan backtest
    # =========================================
    result = run_rotational_backtest(df, sector, capital)

    return result
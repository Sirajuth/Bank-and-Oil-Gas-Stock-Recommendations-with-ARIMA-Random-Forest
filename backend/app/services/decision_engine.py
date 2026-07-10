# decision_engine.py
from app.services.pipeline_bank import run_pipeline_bank
from app.services.pipeline_oilgas import run_pipeline_oilgas
from app.core.model_loader import model_loader

PIPELINE_MAP = {
    "bank": run_pipeline_bank,
    "oilgas": run_pipeline_oilgas
}

def run_prediction(sector: str):
    if sector not in PIPELINE_MAP:
        raise ValueError(f"Pipeline for sector '{sector}' not found")

    # 1️⃣ Jalankan pipeline, dapat full dataframe
    df = PIPELINE_MAP[sector]()
    
    # 2️⃣ Load model + feature list + model_package (metadata)
    model, feature_list, model_package = model_loader(sector)

    # 3️⃣ Rename kolom merge suffix agar sesuai feature_list
    rename_map = {}
    for f in feature_list:
        if f + '_x' in df.columns:
            rename_map[f + '_x'] = f
        elif f + '_y' in df.columns:
            rename_map[f + '_y'] = f

    df = df.rename(columns=rename_map)

    print("All columns in DF:", df.columns.tolist())
    
    # 4️⃣ Cek apakah semua feature ada di dataframe
    missing_features = [f for f in feature_list if f not in df.columns]
    if missing_features:
        raise ValueError(f"Missing features in dataframe for model: {missing_features}")

    # 5️⃣ Ambil subset kolom model + isi NaN dengan 0
    X = df[feature_list].fillna(0)

    # 6️⃣ Predict probabilitas
    probs = model.predict_proba(X)

    # 7️⃣ Pastikan kolom Close ada
    if 'Close_x' in df.columns:
        df = df.rename(columns={'Close_x': 'Close'})
    elif 'Close_y' in df.columns:
        df = df.rename(columns={'Close_y': 'Close'})
    elif 'Close' not in df.columns:
        df['Close'] = X.get('Close', 0)

    # 8️⃣ Tambahkan probabilitas ke dataframe
    df["prob_down"] = probs[:, 0]
    df["prob_up"] = probs[:, 1]

    # 9️⃣ Threshold dari quantile training
    upper = model_package.get('upper', 0.65)
    lower = model_package.get('lower', 0.35)

    # 🔹 Adaptive confidence gap
    gap_threshold = model_package.get('confidence_gap', 0.05)

    def map_signal(p_up, p_down):
        gap = abs(p_up - p_down)

        # jika confidence kecil → HOLD
        if gap < gap_threshold:
            return "HOLD"

        if p_up > upper:
            return "BUY"
        elif p_up < lower:
            return "SELL"
        else:
            return "HOLD"

    df["signal"] = df.apply(
        lambda r: map_signal(r["prob_up"], r["prob_down"]),
        axis=1
    )

    # 10️⃣ Pilih kolom output API
    cols = [
        "Ticker",
        "Date",
        "Close",
        "prob_up",
        "ARIMA_Forecast_H7",
        "prob_down",
        "signal"
    ]

    return df[cols]
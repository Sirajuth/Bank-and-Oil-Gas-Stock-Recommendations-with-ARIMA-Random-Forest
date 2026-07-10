# backend/app/services/generate_arima_cache.py

import pandas as pd
from pathlib import Path
from app.services.arima_engine import generate_arima

# ===============================
# Paths
# ===============================
BASE_DIR = Path(__file__).resolve().parent.parent
HISTORY_DIR = BASE_DIR / "storage" / "history"
CACHE_DIR = BASE_DIR / "cache"
CACHE_DIR.mkdir(exist_ok=True)

# ===============================
# Cari semua price history CSV di history/
# ===============================
price_files = list(HISTORY_DIR.glob("*_price_history.csv"))

if not price_files:
    raise FileNotFoundError(f"No price history CSV found in {HISTORY_DIR}")

# ===============================
# Load & gabungkan semua sektor
# ===============================
all_prices = []
for file in price_files:
    df = pd.read_csv(file)
    
    required_cols = ["Ticker", "Date", "Open", "High", "Low", "Close", "Volume"]
    missing = [c for c in required_cols if c not in df.columns]
    if missing:
        raise ValueError(f"Missing columns in {file.name}: {missing}")
    
    all_prices.append(df)

combined_df = pd.concat(all_prices, ignore_index=True)
combined_df["Ticker"] = combined_df["Ticker"].astype(str)
combined_df["Date"] = pd.to_datetime(combined_df["Date"], errors="coerce")

# ===============================
# Generate ARIMA features (pakai log-return)
# ===============================
arima_features = generate_arima(combined_df)

# ===============================
# Save ke cache (Parquet)
# ===============================
cache_path = CACHE_DIR / "arima_features.parquet"
arima_features.to_parquet(cache_path, index=False)
print(f"✅ ARIMA cache successfully saved to {cache_path}")
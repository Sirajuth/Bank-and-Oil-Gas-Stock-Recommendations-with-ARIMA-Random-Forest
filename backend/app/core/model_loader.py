import joblib
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

def model_loader(sector):
    path = BASE_DIR / f"models/{sector}/random_forest_01.pkl"
    model_package = joblib.load(path)

    # ambil isi dictionary
    model = model_package['model']
    features = model_package['features']

    return model, features, model_package  # kembalikan juga package lengkap jika butuh metadata
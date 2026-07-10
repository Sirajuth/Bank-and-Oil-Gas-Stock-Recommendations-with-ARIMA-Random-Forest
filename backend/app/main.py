from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import upload, predict, backtest, recommendation, ticker_predict, latest_price_date, update_price

app = FastAPI(title="SAPMHDA API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(update_price.router, prefix="/update", tags=["UpdatePrice"])
app.include_router(upload.router, prefix="/upload", tags=["Upload"])
app.include_router(predict.router, prefix="/predict", tags=["Predict"])
app.include_router(backtest.router, prefix="/backtest", tags=["Backtest"])
app.include_router(latest_price_date.router, prefix="/latest_price_date", tags=["GetDate"])
app.include_router(recommendation.router, prefix="/recommendation", tags=["Rekomendasi"])
app.include_router(ticker_predict.router, prefix="/ticker_predict", tags=["Prediksi"])


@app.get("/")
def root():
    return {"message": "REKOMENDASI SAHAM Backend Running"}
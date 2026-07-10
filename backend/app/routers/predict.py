from fastapi import APIRouter, HTTPException

from app.services.decision_engine import run_prediction

router = APIRouter()


@router.post("/{sector}")
def predict(sector: str):

    if sector not in ["bank", "oilgas"]:
        raise HTTPException(
            status_code=400,
            detail="Sector not supported"
        )

    try:

        latest = run_prediction(sector)

        prediction = latest.to_dict(orient="records")

        return {
            "sector": sector,
            "rows": len(prediction),
            "prediction": prediction
        }

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )
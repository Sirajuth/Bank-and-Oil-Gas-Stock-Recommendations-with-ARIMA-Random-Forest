from fastapi import APIRouter

from ..services.backtest_training_engine import run_training_backtest
from ..services.backtest_live_engine import run_live_backtest

router = APIRouter()


@router.get("/backtest/training")

def backtest_training(sector: str, capital: int = 100000000):

    result = run_training_backtest(
        df=None,
        sector=sector, 
        capital=capital
    )

    return result


@router.get("/backtest/live")

def backtest_live(sector: str, capital: int = 100000000):

    result = run_live_backtest(
        df=None,
        sector=sector, 
        capital=capital
    )
    return result
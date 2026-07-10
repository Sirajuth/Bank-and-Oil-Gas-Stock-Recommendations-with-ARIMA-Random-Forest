import pandas as pd
import numpy as np

def run_rotational_backtest(
    df_test,
    sector,
    initial_capital=100_000_000,
    buy_fee=0.0015,   # 0.15%
    sell_fee=0.0025   # 0.25%
):
    
    capital = initial_capital
    position = None
    entry_price = 0
    entry_date = None

    backtest_log = []
    trade_log = []
    equity_curve = []

    # 1. URUTAN WAJIB: Date (Kronologis)
    df_test = df_test.sort_values("Date")

    for date, group in df_test.groupby("Date"):
        buys = group[group["Final_Signal"] == 1]
        action = "HOLD"
        curr_price = 0
        floating_ret = 0

        # =========================================================
        # STEP 1: LOGIC JUAL
        # =========================================================
        if position is not None:
            current = group[group["Ticker"] == position]

            if not current.empty:
                signal = current.iloc[0]["Final_Signal"]
                price = current.iloc[0]["Close"]

                curr_price = price
                floating_ret = (price / entry_price) - 1

                if signal != 1:  # EXIT SIGNAL

                    # =========================
                    # RETURN SETELAH FEE
                    # =========================
                    gross_return = price / entry_price

                    # fee beli + fee jual
                    net_return = gross_return * (1 - sell_fee)

                    # capital sudah terpotong fee beli saat entry
                    capital *= net_return

                    ret = (
                        ((price * (1 - sell_fee)) /
                        (entry_price * (1 + buy_fee))) - 1
                    )

                    trade_log.append({
                        "Ticker": position,
                        "Entry_Date": entry_date,
                        "Exit_Date": date,
                        "In": entry_price,
                        "Out": price,
                        "Return": ret,
                    })

                    action = "SELL"
                    position = None

                else:
                    action = "HOLD"

            else:
                action = "HOLD"

        # =========================================================
        # STEP 2: LOGIC BELI
        # =========================================================
        if position is None:

            if not buys.empty:

                best = buys.sort_values(
                    ["Prob_Up", "Ticker"],
                    ascending=[False, True]
                ).iloc[0]

                position = best["Ticker"]
                entry_price = best["Close"]
                entry_date = date
                curr_price = entry_price

                # =========================
                # POTONG FEE BELI
                # =========================
                capital *= (1 - buy_fee)

                if "SELL" in action:
                    action = "SELL & BUY"
                else:
                    action = "BUY"

            else:
                if action != "SELL":
                    action = "HOLD"

        # =========================================================
        # STEP 3: RECORDING EQUITY & LOG
        # =========================================================
        val_now = capital

        if position is not None:
            p_curr = group[group["Ticker"] == position]

            if not p_curr.empty:

                # mark-to-market
                val_now = capital * (
                    p_curr.iloc[0]["Close"] / entry_price
                )

        equity_curve.append({
            "Date": date,
            "Capital": val_now,
        })

        backtest_log.append({
            "Date": date,
            "Ticker": position if position else "CASH",
            "Action": action,
            "Capital": val_now,
        })

    # =========================================================
    # POST ANALYSIS
    # =========================================================
    df_trades = pd.DataFrame(trade_log)
    df_equity = pd.DataFrame(equity_curve)

    total_days = df_test["Date"].nunique()
    start_date = df_test["Date"].min()
    end_date = df_test["Date"].max()

    if len(df_trades) > 0:

        df_trades.insert(0, "No", range(1, len(df_trades) + 1))

        df_trades["Entry_Date"] = pd.to_datetime(
            df_trades["Entry_Date"]
        ).dt.date

        df_trades["Exit_Date"] = pd.to_datetime(
            df_trades["Exit_Date"]
        ).dt.date

        df_trades["Hold_Days"] = (
            pd.to_datetime(df_trades["Exit_Date"]) -
            pd.to_datetime(df_trades["Entry_Date"])
        ).dt.days

        win_rate = (df_trades["Return"] > 0).mean() * 100

        avg_gain = (
            df_trades[df_trades["Return"] > 0]["Return"]
            .mean() * 100
        )

        avg_loss = (
            df_trades[df_trades["Return"] <= 0]["Return"]
            .mean() * 100
        )

        avg_hold = df_trades["Hold_Days"].mean()

    else:
        avg_hold = 0
        win_rate = 0
        avg_gain = 0
        avg_loss = 0

    total_return = (
        equity_curve[-1]["Capital"] / initial_capital - 1
    ) * 100

    max_dd = (
        (df_equity["Capital"] / df_equity["Capital"].cummax()) - 1
    ).min() * 100

    return {
        "summary": {
            "sector": sector,
            "periode_start": str(start_date),
            "periode_end": str(end_date),
            "total_days": int(total_days),
            "modal_awal": initial_capital,
            "modal_akhir": float(equity_curve[-1]["Capital"]),
            "total_return": float(total_return),
            "max_drawdown": float(max_dd),
            "win_rate": float(win_rate),
            "avg_gain": float(avg_gain),
            "avg_loss": float(avg_loss),
            "avg_hold_days": float(avg_hold),
            "total_trades": len(df_trades),
        },
        "equity_curve": equity_curve,
        "trade_log": df_trades.to_dict(orient="records"),
        "daily_log": backtest_log,
    }
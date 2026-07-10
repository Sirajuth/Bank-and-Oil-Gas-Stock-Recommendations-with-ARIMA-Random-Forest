# app/services/arima_engine.py

import numpy as np
import pandas as pd

from statsmodels.tsa.stattools import adfuller
from pmdarima import auto_arima


def generate_arima(df: pd.DataFrame) -> pd.DataFrame:

    epsilon = 1e-9

    df = df.copy()

    # =====================
    # STRUCTURE SAFETY
    # =====================

    if "Ticker" not in df.columns:
        if df.index.name == "Ticker":
            df = df.reset_index()

    if "Ticker" not in df.columns:
        raise ValueError(f"TICKER COLUMN MISSING → {df.columns}")

    df["Ticker"] = df["Ticker"].astype(str)
    df["Date"] = pd.to_datetime(df["Date"])

    df = df.sort_values(["Ticker", "Date"]).reset_index(drop=True)

    all_rows = []

    # =====================
    # PROCESS PER TICKER
    # =====================

    for ticker, t_data in df.groupby("Ticker"):

        t_data = t_data.copy().sort_values("Date")

        if len(t_data) < 40:
            continue

        t_data["LogClose"] = np.log(t_data["Close"].replace(0, np.nan))
        t_data["LogClose"] = t_data["LogClose"].ffill().bfill()

        # =====================
        # STATIONARITY TEST
        # =====================

        try:
            result = adfuller(t_data["LogClose"].dropna())
            p_value = result[1]
        except:
            p_value = 1.0

        if p_value <= 0.05:

            t_data["Final_Series"] = t_data["LogClose"]
            d_val = 0

        else:

            t_data["Final_Series"] = t_data["LogClose"]
            d_val = 1

        t_data = t_data.dropna(subset=["Final_Series"])

        series = t_data["Final_Series"]

        if len(series) < 25:
            continue

        # =====================
        # FIT MODEL
        # =====================

        try:

            series = series.tail(120)

            model = auto_arima(
                series,
                d=d_val,
                seasonal=False,
                start_p=1,
                start_q=1,
                max_p=3,
                max_q=3,
                max_d=1,
                stepwise=True,
                suppress_warnings=True,
                error_action="ignore",
                trace=True
            )

            pred, conf = model.predict(n_periods=7, return_conf_int=True)

            # =====================
            # RECONSTRUCT PRICE
            # =====================

            last_log_price = t_data["LogClose"].iloc[-1]

            if d_val == 1:

                forecast_log = last_log_price + np.cumsum(pred)

                conf_low = last_log_price + np.cumsum(conf[:, 0])
                conf_high = last_log_price + np.cumsum(conf[:, 1])

            else:

                forecast_log = pred
                conf_low = conf[:, 0]
                conf_high = conf[:, 1]

            forecast_price = np.exp(forecast_log)
            conf_low_price = np.exp(conf_low)
            conf_high_price = np.exp(conf_high)

            # =====================
            # MATCH TRAINING LOGIC
            # =====================

            forecast_h5 = float(forecast_price[4])
            ci_h5 = float(conf_high_price[4] - conf_low_price[4])

            forecast_h7 = forecast_h5 * 1.01
            ci_width = ci_h5 * 1.2

            in_sample = model.predict_in_sample()

            res = series.iloc[-len(in_sample):].values - in_sample

            res_series = pd.Series(res)

            res_mean = res_series.tail(5).mean()

            res_std = res_series.tail(5).std()

        except Exception:

            # =====================
            # FALLBACK
            # =====================

            forecast_h7 = t_data["Close"].tail(5).mean()

            ci_width = t_data["Close"].std()

            res_mean = 0

            res_std = series.std()

        # =====================
        # CREATE ROW
        # =====================

        latest_row = t_data.iloc[-1:].copy()

        latest_row["ARIMA_Forecast_H7"] = forecast_h7
        latest_row["ARIMA_CI_Width_H7"] = ci_width
        latest_row["ARIMA_Res_Mean"] = res_mean
        latest_row["ARIMA_Res_Std"] = res_std

        all_rows.append(latest_row)

    # =====================
    # RESULT CHECK
    # =====================

    if len(all_rows) == 0:
        raise ValueError("ARIMA FAILED FOR ALL TICKERS")

    df = pd.concat(all_rows, ignore_index=True)

    # =====================
    # OPTIONAL COLUMNS
    # =====================

    optional_cols = [
        "ROE",
        "PER",
        "EPS_Growth",
        "DER",
        "RSI14"
    ]

    for col in optional_cols:
        if col not in df.columns:
            df[col] = 0

    # =====================
    # HYBRID FEATURES
    # =====================

    df['Forecast_Strength'] = df['ARIMA_Forecast_H7'] / (df['ARIMA_CI_Width_H7'] + epsilon)

    df['Forecast_x_ROE'] = df['ARIMA_Forecast_H7'] * df['ROE']

    df['Residual_x_Growth'] = df['ARIMA_Res_Mean'] * df['EPS_Growth']

    df['Risk_Fragility'] = df['ARIMA_CI_Width_H7'] * df['DER']

    df['Momentum_Confirm'] = df['RSI14'] * df['Forecast_Strength']

    # =====================
    # CROSS SECTIONAL
    # =====================

    df['ROE_Rank'] = df.groupby('Date')['ROE'].rank(pct=True)

    df['PER_Rank'] = df.groupby('Date')['PER'].rank(pct=True)

    df['Forecast_Strength_Rank'] = df.groupby('Date')['Forecast_Strength'].rank(pct=True)

    # =====================
    # COMPOSITE FEATURES
    # =====================

    df['Cheap_Strong'] = (
        df['Forecast_Strength']
        * df['ROE_Rank']
        * (1 - df['PER_Rank'])
    )

    df['Fragile_Filter'] = (
        df['Risk_Fragility']
        * (1 - df['ROE_Rank'])
    )

    df = df.sort_values(by=['Date', 'Ticker']).reset_index(drop=True)

    df.replace([np.inf, -np.inf], 0, inplace=True)

    df.fillna(0, inplace=True)

    return df
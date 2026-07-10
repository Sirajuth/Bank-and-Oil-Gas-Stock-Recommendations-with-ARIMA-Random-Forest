const BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

const safeNumber = (val: any): number => {
  if (val === null || val === undefined) return 0;
  if (typeof val !== "number") return Number(val) || 0;
  if (!isFinite(val) || isNaN(val)) return 0;
  return val;
};

const sanitizeRecommendationItems = (items: any[]) => {
  return items.map((item) => ({
    ...item,
    Close: safeNumber(item.Close),
    ARIMA_Forecast_H7: safeNumber(item.ARIMA_Forecast_H7),
    predicted_return: safeNumber(item.predicted_return),
    prob_up: safeNumber(item.prob_up),
    confidence: safeNumber(item.confidence),
  }));
};

export interface BacktestData {
  summary: {
    sector: string;
    total_return: number;
    win_rate: number;
    max_drawdown: number;
    periode_start: string;
    periode_end: string;
    modal_awal: number;
    modal_akhir: number;
    avg_gain: number;
    avg_loss: number;
    avg_hold_days: number;
    total_trades: number;
  };
  equity_curve: {
    Date: string;
    Capital: number;
  }[];
  daily_log: {
    Date: number;
    Ticker: string;
    Action: string;
    Capital: number;
  }[];
}

export interface RecommendationItem {
  Ticker: string;
  Close: number;
  ARIMA_Forecast_H7: number;
  predicted_return: number;
  prob_up: number;
  confidence: number;
  signal: "BUY" | "SELL" | "HOLD";
}

export interface RecommendationData {
  sector: string;
  items: RecommendationItem[];
}

export interface PredictionData {
  ticker: string;
  sector: string;
  date: string;
  close_price: number;
  forecast_price_h7: number;
  predicted_return: number;
  recommendation: "BUY" | "SELL" | "HOLD";
  price_chart: { date: string; actual?: number; predicted?: number }[];
  chartColor: string;
  signalColor?: string;
}

export interface UpdatedDate {
  sector: string;
  last_date: string;
  tickers_count: number;
  last_prices: {
    Ticker: string;
    Close: number;
  }[];
}

const api = {
  getUpdatedDate: async (): Promise<UpdatedDate> => {
    const res = await fetch(
      `${BASE_URL}/latest_price_date/latest_price_date?sector=bank`
    );

    if (!res.ok) {
      throw new Error("Failed to fetch latest price date");
    }

    return res.json();
  },

  // BACKTEST OOS
  getBacktestOOSBank: async (): Promise<BacktestData[]> => {
    const res = await fetch(
      `${BASE_URL}/backtest/backtest/training?sector=bank&capital=100000000`
    );
    const data = await res.json();
    return Array.isArray(data) ? data : [data];
  },

  getBacktestOOSOilGas: async (): Promise<BacktestData[]> => {
    const res = await fetch(
      `${BASE_URL}/backtest/backtest/training?sector=oilgas&capital=100000000`
    );
    const data = await res.json();
    return Array.isArray(data) ? data : [data];
  },

  // BACKTEST LIVE
  getBacktestBank: async (): Promise<BacktestData[]> => {
    const res = await fetch(
      `${BASE_URL}/backtest/backtest/live?sector=bank&capital=100000000`
    );
    const data = await res.json();
    return Array.isArray(data) ? data : [data];
  },

  getBacktestOilGas: async (): Promise<BacktestData[]> => {
    const res = await fetch(
      `${BASE_URL}/backtest/backtest/live?sector=oilgas&capital=100000000`
    );
    const data = await res.json();
    return Array.isArray(data) ? data : [data];
  },

  // REKOMENDASI
  getRecommendationsBank: async (): Promise<RecommendationData[]> => {
    const res = await fetch(
      `${BASE_URL}/recommendation/recommendations?sector=bank`
    );

    if (!res.ok) throw new Error("API error");

    const data = await res.json();
    const items = Array.isArray(data) ? data : [data];

    return [
      {
        sector: "bank",
        items: sanitizeRecommendationItems(items),
      },
    ];
  },

  getRecommendationsOilGas: async (): Promise<RecommendationData[]> => {
    const res = await fetch(
      `${BASE_URL}/recommendation/recommendations?sector=oilgas`
    );

    if (!res.ok) {
      console.warn("OilGas recommendation error");
      return [
        {
          sector: "oilgas",
          items: [],
        },
      ];
    }

    const data = await res.json();
    const items = Array.isArray(data) ? data : [data];

    return [
      {
        sector: "oilgas",
        items: sanitizeRecommendationItems(items),
      },
    ];
  },

  // PREDIKSI
  getPrediction: async (
    sector: string,
    ticker: string
  ): Promise<PredictionData> => {
    const res = await fetch(
      `${BASE_URL}/ticker_predict/predict_ticker?sector=${sector}&ticker=${ticker}`
    );
    return res.json();
  },

  // UPDATE DATA HARGA SAHAM (semua sektor)
  triggerUpdate: async (): Promise<{ message: string }> => {
    const res = await fetch(`${BASE_URL}/update/update_price_data`, {
      method: "POST",
    });
    return res.json();
  },

  // UPDATE DATA HARGA SAHAM PER SEKTOR
  triggerUpdateBank: async (): Promise<{ message: string }> => {
    const res = await fetch(`${BASE_URL}/update/update_price_data?sector=bank`, {
      method: "POST",
    });
    return res.json();
  },

  triggerUpdateOilGas: async (): Promise<{ message: string }> => {
    const res = await fetch(`${BASE_URL}/update/update_price_data?sector=oilgas`, {
      method: "POST",
    });
    return res.json();
  },

  // DOWNLOAD TEMPLATE DATA FUNDAMENTAL PER SEKTOR
  downloadFundamentalTemplate: async (): Promise<Blob> => {
    const res = await fetch(`${BASE_URL}/fundamental/download_template`);
    return res.blob();
  },

  downloadFundamentalTemplateBank: async (): Promise<Blob> => {
    const res = await fetch(`${BASE_URL}/fundamental/download_template?sector=bank`);
    return res.blob();
  },

  downloadFundamentalTemplateOilGas: async (): Promise<Blob> => {
    const res = await fetch(`${BASE_URL}/fundamental/download_template?sector=oilgas`);
    return res.blob();
  },

  // UPLOAD DATA FUNDAMENTAL (semua sektor)
  uploadFundamental: async (file: File): Promise<{ message: string }> => {
    const formData = new FormData();
    formData.append("file", file);

    const res = await fetch(`${BASE_URL}/upload/upload`, {
      method: "POST",
      body: formData,
    });
    return res.json();
  },

  // UPLOAD DATA FUNDAMENTAL PER SEKTOR
  uploadFundamentalBank: async (file: File): Promise<{ message: string }> => {
    const formData = new FormData();
    formData.append("file", file);

    const res = await fetch(`${BASE_URL}/upload/upload?sector=bank`, {
      method: "POST",
      body: formData,
    });
    return res.json();
  },

  uploadFundamentalOilGas: async (file: File): Promise<{ message: string }> => {
    const formData = new FormData();
    formData.append("file", file);

    const res = await fetch(`${BASE_URL}/upload/upload?sector=oilgas`, {
      method: "POST",
      body: formData,
    });
    return res.json();
  },
};

export default api;
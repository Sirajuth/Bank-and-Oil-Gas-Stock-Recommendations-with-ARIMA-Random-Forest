import { useState } from "react";
import {
  AreaChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from "recharts";
import api, { PredictionData } from "../services/api";
import styles from "../styles/Prediction.module.css";

const SECTORS: Record<string, string[]> = {
  Perbankan: ["BBRI.JK", "BBNI.JK", "BMRI.JK", "BBCA.JK", "BBTN.JK"],
  "Minyak dan Gas Bumi": ["AKRA.JK", "ENRG.JK", "MEDC.JK", "PGAS.JK", "RAJA.JK"],
};

export default function Prediction() {
  const [sector, setSector] = useState("Perbankan");
  const [ticker, setTicker] = useState("BBRI.JK");
  const [data, setData] = useState<PredictionData | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

// @title REVISI TANPA UBAH STRUKTUR (CUMA WARNA)
  const handlePredict = () => {
    if (!sector || !ticker) return;

    const sectorMap: Record<string, string> = {
        Perbankan: "bank",
        "Minyak dan Gas Bumi": "oilgas",
    };

    const apiSector = sectorMap[sector];

    setLoading(true);
    setError(null);

    api
        .getPrediction(apiSector, ticker)
        .then((res) => {
            const lastPrice = res.close_price;
            const forecastPrice = res.forecast_price_h7;

            const price_chart = [
              { date: "Today", actual: lastPrice },
              ...Array.from({ length: 7 }, (_, i) => ({
                  date: `H+${i + 1}`,
                  predicted: lastPrice + ((forecastPrice - lastPrice) * (i + 1)) / 7,
              })),
            ];

            // Warna Chart tetep ikutin arah harga (Ijo naik, Merah turun)
            const chartColor = forecastPrice >= lastPrice ? "#00FF00" : "#FF3131";

            // WARNA SINYAL: Murni berdasarkan status rekomendasi
            const signalColor = res.recommendation === "BUY" ? "#00FF00" : 
                                res.recommendation === "SELL" ? "#FF3131" : "#888888";

            setData({
              ...res,
              price_chart,
              chartColor,
              signalColor, // Masukin warna sinyal ke sini
              predicted_return: +(res.predicted_return * 100).toFixed(2),
            });
        })
        .catch(() => setError("Gagal memuat data Prediksi"))
        .finally(() => setLoading(false));
  };

  const getSignalClass = (signal: string) => {
    if (signal === "BUY") return styles.signalBuy;
    if (signal === "SELL") return styles.signalSell;
    return styles.signalHold;
  };

  return (
    <div className={styles.tabContent}>
      {/* Search Bar */}
      <div className={styles.searchCard}>
        <div className={styles.searchRow}>
          <div className={styles.fieldGroup}>
            <label className={styles.fieldLabel}>Sektor</label>
            <select
              className={styles.fieldInput}
              value={sector}
              onChange={(e) => {
                setSector(e.target.value);
                setTicker(SECTORS[e.target.value][0]);
              }}
            >
              {Object.keys(SECTORS).map((s) => (
                <option key={s} value={s}>
                  {s}
                </option>
              ))}
            </select>
          </div>

          <div className={styles.fieldGroup}>
            <label className={styles.fieldLabel}>Ticker</label>
            <select
              className={styles.fieldInput}
              value={ticker}
              onChange={(e) => setTicker(e.target.value)}
            >
              {SECTORS[sector].map((t) => (
                <option key={t} value={t}>
                  {t}
                </option>
              ))}
            </select>
          </div>

          <button className={styles.predictBtn} onClick={handlePredict}>
            Prediksi
          </button>
        </div>
      </div>

      {/* Result */}
      {loading && <div className={styles.loading}>Memuat prediksi...</div>}
      {error && <div className={styles.error}>{error}</div>}

      {data && !loading && (
        <div className={styles.resultCard}>
          <h2 className={styles.resultTitle}>{data.ticker}</h2>
          <div className={styles.resultBody}>
            <div className={styles.chartArea} style={{ backgroundColor: '#000', padding: '15px', borderRadius: '8px', border: '1px solid #333' }}>
                <ResponsiveContainer width="100%" height={300}>
                    <AreaChart data={data.price_chart}>
                    <defs>
                        <linearGradient id="colorTrend" x1="0" y1="0" x2="0" y2="1">
                          <stop offset="5%" stopColor={data.chartColor} stopOpacity={0.3} />
                          <stop offset="95%" stopColor={data.chartColor} stopOpacity={0} />
                        </linearGradient>
                    </defs>
                    <CartesianGrid strokeDasharray="3 3" stroke="#222" vertical={false} />
                    <XAxis dataKey="date" tick={{ fontSize: 11, fill: '#fff' }} axisLine={{ stroke: '#444' }} />
                    <YAxis tick={{ fontSize: 11, fill: '#fff' }} axisLine={{ stroke: '#444' }} domain={['auto', 'auto']} />
                    <Tooltip contentStyle={{ backgroundColor: '#111', border: '1px solid #444', color: '#fff' }} />
                    <Legend wrapperStyle={{ paddingTop: '10px', color: '#fff' }} />
                    <Area type="monotone" dataKey="actual" stroke="#00FF00" fill="none" strokeWidth={3} name="Actual Price" dot={false} />
                    <Area type="monotone" dataKey="predicted" stroke={data.chartColor} fill="url(#colorTrend)" strokeWidth={3} strokeDasharray="5 5" name="Predicted Price" dot={false} />
                    </AreaChart>
                </ResponsiveContainer>
            </div>

            <div className={styles.statsArea}>
              <div className={styles.statRow}>
                <span className={styles.statLabel}>Date</span>
                <span className={styles.statValue}>{data.date}</span>
              </div>
              <div className={styles.statRow}>
                <span className={styles.statLabel}>Latest Close Price</span>
                <span className={styles.statValue}>Rp.{data.close_price.toLocaleString("id-ID")}</span>
              </div>
              <div className={styles.statRow}>
                <span className={styles.statLabel}>Predicted Close Price (H+7)</span>
                <span className={styles.statValue}>Rp.{data.forecast_price_h7.toLocaleString("id-ID")}</span>
              </div>
              <div className={styles.statRow}>
                <span className={styles.statLabel}>Estimated Return</span>
                <span className={styles.statValue} style={{ color: data.chartColor }}>
                    {data.predicted_return >= 0 ? '▲' : '▼'} {Math.abs(data.predicted_return).toFixed(2)}%
                </span>
              </div>

              {/* SINYAL: Warna Murni BUY (Ijo), SELL (Merah), HOLD (Abu) */}
              <div
                className={styles.signalTeks}
                style={{ 
                    color: data.signalColor, // PAKE SIGNAL COLOR
                    fontSize: '28px',
                    fontWeight: '900',
                    textAlign: 'center',
                    marginTop: '20px',
                    textTransform: 'uppercase'
                }}
              >
                {data.recommendation}
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
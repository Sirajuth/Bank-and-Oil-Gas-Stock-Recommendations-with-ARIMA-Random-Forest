import { useEffect, useState } from "react";
import api, { RecommendationData } from "../services/api";
import styles from "../styles/Recommendation.module.css";

const sectorNameMap: Record<string, string> = {
  bank: "Perbankan",
  oilgas: "Minyak dan Gas Bumi",
};

const safeNumber = (val: any): number => {
  const num = Number(val);
  if (!isFinite(num) || isNaN(num)) return 0;
  return num;
};

export default function Recommendation() {
  const [data, setData] = useState<RecommendationData[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchData = async () => {
      try {

        const [bank, oilgas] = await Promise.all([
          api.getRecommendationsBank(),
          api.getRecommendationsOilGas(),
        ]);

        const combined = [...bank, ...oilgas];

        setData(combined);

      } catch {
        setError("Gagal memuat data Rekomendasi");
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, []);

  if (loading) return <div className={styles.loading}>Memuat data...</div>;
  if (error) return <div className={styles.error}>{error}</div>;

  const getSignalClass = (signal: string) => {
    if (signal === "BUY") return styles.signalBuy;
    if (signal === "SELL") return styles.signalSell;
    return styles.signalHold;
  };

  return (
    <div className={styles.tabContent}>
      {data.map((sector) => (
        <div key={sector.sector} className={styles.sectorCard}>

          {/* SECTOR TITLE */}
          <h2 className={styles.sectorTitle}>
            {sectorNameMap[sector.sector] ?? sector.sector}
          </h2>

          <div className={styles.itemList}>
            {sector.items.map((item) => (
              <div
                key={item.Ticker}
                className={`${styles.stockRow} ${getSignalClass(item.signal)}`}
              >
                <span className={styles.ticker}>{item.Ticker}</span>

                <div className={styles.priceGroup}>
                  <span className={styles.priceLabel}>
                    Latest{"\n"}Close Price
                  </span>
                  <span className={styles.priceValue}>
                    Rp.{safeNumber(item.Close).toLocaleString("id-ID")}
                  </span>
                </div>

                <div className={styles.priceGroup}>
                  <span className={styles.priceLabel}>
                    Predicted{"\n"}Close Price
                  </span>
                  <span className={styles.priceValue}>
                    Rp.{safeNumber(item.ARIMA_Forecast_H7).toLocaleString("id-ID")}
                  </span>
                </div>

                <div className={styles.priceGroup}>
                  <span className={styles.priceLabel}>
                    Estimated{"\n"}Return
                  </span>
                  <span className={styles.priceValue}>
                    {item.predicted_return > 0 ? "+" : ""}
                    {(safeNumber(item.predicted_return) * 100).toFixed(2)}%
                  </span>
                </div>

                <div className={styles.priceGroup}>
                  <span className={styles.priceLabel}>
                    Probability{"\n"}Up
                  </span>
                  <span className={styles.priceValue}>
                    {(safeNumber(item.prob_up) * 100).toFixed(2)}%
                  </span>
                </div>

                <div className={styles.priceGroup}>
                  <span className={styles.priceLabel}>Confidence</span>
                  <span className={styles.priceValue}>
                    {(safeNumber(item.confidence) * 100).toFixed(2)}%
                  </span>
                </div>

                <span className={styles.signalBadge}>{item.signal}</span>
              </div>
            ))}
          </div>

        </div>
      ))}
    </div>
  );
}
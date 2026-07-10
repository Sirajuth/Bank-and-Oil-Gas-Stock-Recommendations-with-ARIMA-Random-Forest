import { useEffect, useState } from "react";
import {
  AreaChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from "recharts";
import api, { BacktestData } from "../services/api";
import styles from "../styles/Backtest.module.css";

const sectorNameMap: Record<string, string> = {
  bank: "Perbankan",
  oilgas: "Minyak dan Gas Bumi",
};

export default function Backtest() {
  const [data, setData] = useState<BacktestData[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchData = async () => {
      try {

        const [bank, oilgas] = await Promise.all([
          api.getBacktestBank(),
          api.getBacktestOilGas(),
        ]);

        const combined = [...bank, ...oilgas];

        setData(combined);

      } catch {
        setError("Gagal memuat data Backtesting Live");
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, []);

  if (loading) return <div className={styles.loading}>Memuat data...</div>;
  if (error) return <div className={styles.error}>{error}</div>;

  return (
    <div className={styles.tabContent}>
      {data.map((sector) => (
        <div key={sector.summary.sector} className={styles.sectorCard}>
          
          {/* SECTOR TITLE */}
          <h2 className={styles.sectorTitle}>
            {sectorNameMap[sector.summary.sector] ?? sector.summary.sector}
          </h2>

          <div className={styles.cardBody}>

            {/* ===================== */}
            {/* EQUITY CURVE */}
            {/* ===================== */}

            <div
              className={styles.chartArea}
              style={{
                backgroundColor: "#000",
                padding: "15px",
                borderRadius: "8px",
              }}
            >
              <ResponsiveContainer width="100%" height={300}>
                <AreaChart data={sector.equity_curve}>
                  <defs>
                    <linearGradient id="colorVal" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="#00FF00" stopOpacity={0.4} />
                      <stop offset="95%" stopColor="#00FF00" stopOpacity={0} />
                    </linearGradient>
                  </defs>

                  <CartesianGrid strokeDasharray="3 3" stroke="#333" vertical={false} />

                  <XAxis
                    dataKey="Date"
                    tick={{ fontSize: 11, fill: "#fff" }}
                    axisLine={{ stroke: "#444" }}
                  />

                  <YAxis
                    tick={{ fontSize: 11, fill: "#fff" }}
                    axisLine={{ stroke: "#444" }}
                    tickFormatter={(value) =>
                      `Rp ${(value / 1000000).toFixed(0)}jt`
                    }
                  />

                  <Tooltip
                    contentStyle={{
                      backgroundColor: "#111",
                      border: "1px solid #444",
                      color: "#fff",
                    }}
                    itemStyle={{ color: "#00FF00" }}
                  />

                  <Area
                    type="monotone"
                    dataKey="Capital"
                    stroke="#00FF00"
                    fill="url(#colorVal)"
                    strokeWidth={3}
                    dot={false}
                    activeDot={{ r: 6, strokeWidth: 0 }}
                  />
                </AreaChart>
              </ResponsiveContainer>
            </div>

            {/* ===================== */}
            {/* SUMMARY STATS */}
            {/* ===================== */}

            <div className={styles.statsArea}>
              <div className={styles.bigStats}>
                <div className={styles.bigStat}>
                  <span className={styles.bigStatValue}>
                    {sector.summary.total_return.toFixed(1)}%
                  </span>
                  <span className={styles.bigStatLabel}>Total Return</span>
                </div>

                <div className={styles.bigStat}>
                  <span className={styles.bigStatValue}>
                    {sector.summary.win_rate.toFixed(1)}%
                  </span>
                  <span className={styles.bigStatLabel}>Win Rate</span>
                </div>

                <div className={styles.bigStat}>
                  <span className={styles.bigStatValue}>
                    {sector.summary.max_drawdown.toFixed(1)}%
                  </span>
                  <span className={styles.bigStatLabel}>Max Drawdown</span>
                </div>
              </div>

              <div className={styles.detailStats}>
                <div className={styles.detailRow}>
                  <span>Periode</span>
                  <span>
                    : {sector.summary.periode_start} - {sector.summary.periode_end}
                  </span>
                </div>

                <div className={styles.detailRow}>
                  <span>Modal Awal</span>
                  <span>
                    : Rp. {sector.summary.modal_awal.toLocaleString("id-ID")}
                  </span>
                </div>

                <div className={styles.detailRow}>
                  <span>Modal Akhir</span>
                  <span>
                    : Rp. {sector.summary.modal_akhir.toLocaleString("id-ID")}
                  </span>
                </div>

                <div className={styles.detailRow}>
                  <span>Avg Gain</span>
                  <span>: {sector.summary.avg_gain.toFixed(1)}%</span>
                </div>

                <div className={styles.detailRow}>
                  <span>Avg Loss</span>
                  <span>: {sector.summary.avg_loss.toFixed(1)}%</span>
                </div>

                <div className={styles.detailRow}>
                  <span>Avg Hold Days</span>
                  <span>: {sector.summary.avg_hold_days}</span>
                </div>

                <div className={styles.detailRow}>
                  <span>Total Trades</span>
                  <span>: {sector.summary.total_trades}</span>
                </div>
              </div>
            </div>

            {/* ===================== */}
            {/* DAILY LOG */}
            {/* ===================== */}

            <div className={styles.tradeLogArea}>
              <h3 style={{ color: "#000", marginBottom: "10px" }}>
                Trade Log
              </h3>

              <div
                style={{
                  maxHeight: "260px",
                  overflowY: "auto",
                  backgroundColor: "#0a0a0a",
                  border: "1px solid #333",
                  borderRadius: "6px",
                }}
              >
                <table
                  style={{
                    width: "100%",
                    borderCollapse: "collapse",
                    fontSize: "12px",
                    color: "#ddd",
                  }}
                >
                  <thead
                    style={{
                      backgroundColor: "#111",
                      position: "sticky",
                      top: 0,
                    }}
                  >
                    <tr>
                      <th style={{ padding: "6px" }}>No</th>
                      <th style={{ padding: "6px" }}>Date</th>
                      <th style={{ padding: "6px" }}>Ticker</th>
                      <th style={{ padding: "6px" }}>Action</th>
                      <th style={{ padding: "6px" }}>Capital</th>
                    </tr>
                  </thead>

                  <tbody>
                    {sector.daily_log?.map((log, idx) => (
                      <tr
                        key={idx}
                        style={{
                          textAlign: "center",
                          borderBottom: "1px solid #222",
                          backgroundColor:
                            log.Action === "BUY"
                              ? "rgba(0,255,0,0.08)"
                              : log.Action === "SELL"
                              ? "rgba(255,0,0,0.08)"
                              : "transparent",
                        }}
                      >
                        <td style={{ padding: "6px" }}>{idx + 1}</td>

                        <td style={{ padding: "6px" }}>
                          {log.Date
                            ? new Date(log.Date).toLocaleDateString("id-ID")
                            : "-"}
                        </td>

                        <td style={{ padding: "6px" }}>{log.Ticker ?? "-"}</td>

                        <td
                          style={{
                            padding: "6px",
                            fontWeight: 600,
                            color:
                              log.Action === "BUY"
                                ? "#00ff88"
                                : log.Action === "SELL"
                                ? "#ff4d4d"
                                : "#aaa",
                          }}
                        >
                          {log.Action ?? "-"}
                        </td>

                        <td style={{ padding: "6px" }}>
                          Rp{" "}
                          {typeof log.Capital === "number"
                            ? log.Capital.toLocaleString("id-ID")
                            : "-"}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>

          </div>
        </div>
      ))}
    </div>
  );
}
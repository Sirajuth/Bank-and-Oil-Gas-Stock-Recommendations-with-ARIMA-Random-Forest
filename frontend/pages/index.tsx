import { useEffect, useState } from "react";
import dynamic from "next/dynamic";
import api from "../services/api";
import styles from "../styles/Home.module.css";

const BacktestOOS = dynamic(() => import("../components/BacktestOOS"), { ssr: false });
const Backtest = dynamic(() => import("../components/Backtest"), { ssr: false });
const Recommendation = dynamic(() => import("../components/Recommendation"), { ssr: false });
const Prediction = dynamic(() => import("../components/Prediction"), { ssr: false });
const UpdateData = dynamic(() => import("../components/UpdateData"), { ssr: false });

type Tab = "backtesting-oos" | "backtesting" | "rekomendasi" | "prediksi";

const TABS: { id: Tab; label: string }[] = [
  { id: "backtesting-oos", label: "Backtesting OOS" },
  { id: "backtesting", label: "Backtesting" },
  { id: "rekomendasi", label: "Rekomendasi" },
  { id: "prediksi", label: "Prediksi" },
];

function formatDateIndo(dateStr: string) {
  if (!dateStr) return "—";
  const months = [
    "Januari",
    "Februari",
    "Maret",
    "April",
    "Mei",
    "Juni",
    "Juli",
    "Agustus",
    "September",
    "Oktober",
    "November",
    "Desember",
  ];

  const [year, month, day] = dateStr.split("-");

  const monthName = months[parseInt(month) - 1];

  return `${day} ${monthName} ${year}`;
}

export default function Home() {
  const [activeTab, setActiveTab] = useState<Tab>("backtesting-oos");
  const [updatedDate, setUpdatedDate] = useState<string>("—");
  const [showUpdatePage, setShowUpdatePage] = useState(false);

  useEffect(() => {
    const loadDate = async () => {
      try {
        const res = await api.getUpdatedDate();
        setUpdatedDate(formatDateIndo(res.last_date));
      } catch {
        setUpdatedDate("—");
      }
    };

    loadDate();
  }, []);
  // Called when UpdateData finishes successfully
  const handleUpdateSuccess = (newDate: string) => {
    setUpdatedDate(newDate);
    setShowUpdatePage(false);
  };

  // Show full-page update view
  if (showUpdatePage) {
    return (
      <UpdateData
        onBack={() => setShowUpdatePage(false)}
        onSuccess={handleUpdateSuccess}
      />
    );
  }

  return (
    <div className={styles.page}>
      {/* Header */}
      <header className={styles.header}>
        <div className={styles.headerLeft}>
          <span className={styles.updatedLabel}>Updated Data</span>
          <span className={styles.updatedDate}>{updatedDate}</span>
        </div>

        <div className={styles.headerCenter}>
          <h1 className={styles.title}>REKOMENDASI SAHAM</h1>
          <p className={styles.subtitle}>
            Sektor Perbankan Serta Minyak dan Gas Bumi
          </p>
        </div>

        <div className={styles.headerRight}>
          <button
            className={styles.updateBtn}
            onClick={() => setShowUpdatePage(true)}
          >
            update data <span className={styles.refreshIcon}>↻</span>
          </button>
        </div>
      </header>

      {/* Tab Navigation */}
      <nav className={styles.tabNav}>
        {TABS.map((tab) => (
          <button
            key={tab.id}
            className={`${styles.tabBtn} ${
              activeTab === tab.id ? styles.tabActive : ""
            }`}
            onClick={() => setActiveTab(tab.id)}
          >
            {tab.label}
          </button>
        ))}
      </nav>
      <div className={styles.tabDivider} />

      {/* Tab Content */}
      <main className={styles.main}>
        {activeTab === "backtesting-oos" && <BacktestOOS />}
        {activeTab === "backtesting" && <Backtest />}
        {activeTab === "rekomendasi" && <Recommendation />}
        {activeTab === "prediksi" && <Prediction />}
      </main>
    </div>
  );
}
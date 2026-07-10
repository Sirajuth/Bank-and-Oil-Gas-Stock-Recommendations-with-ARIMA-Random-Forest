import { useState, useRef, ChangeEvent } from "react";
import api from "../services/api";
import styles from "../styles/UpdateData.module.css";

interface Props {
  onBack: () => void;
  onSuccess: (newDate: string) => void;
}

type SlotStatus = "idle" | "loading" | "success" | "error";

// ── Reusable status feedback row ──
function StatusRow({
  status,
  msg,
  onRetry,
}: {
  status: SlotStatus;
  msg: string | null;
  onRetry?: () => void;
}) {
  if (status === "idle") return null;
  return (
    <div className={styles.statusRow}>
      {status === "loading" && (
        <>
          <span className={styles.spinnerIcon}>⟳</span>
          <span className={styles.statusText}>{msg ?? "Memproses..."}</span>
        </>
      )}
      {status === "success" && (
        <>
          <span className={styles.successIcon}>✓</span>
          <span className={styles.statusTextSuccess}>{msg}</span>
          {onRetry && (
            <button className={styles.retryBtn} onClick={onRetry}>
              Ulangi
            </button>
          )}
        </>
      )}
      {status === "error" && (
        <>
          <span className={styles.errorIcon}>✕</span>
          <span className={styles.statusTextError}>{msg}</span>
          {onRetry && (
            <button className={styles.retryBtn} onClick={onRetry}>
              Coba Lagi
            </button>
          )}
        </>
      )}
    </div>
  );
}

// ── Reusable file slot ──
function FileSlot({
  label,
  description,
  file,
  status,
  inputRef,
  onFileChange,
  onRemove,
}: {
  label: string;
  description: string;
  file: File | null;
  status: SlotStatus;
  inputRef: React.RefObject<HTMLInputElement> | React.MutableRefObject<HTMLInputElement>;
  onFileChange: (e: ChangeEvent<HTMLInputElement>) => void;
  onRemove: () => void;
}) {
  return (
    <div
      className={`${styles.slot} ${file ? styles.slotFilled : ""} ${
        status === "success" ? styles.slotSuccess : ""
      } ${status === "error" ? styles.slotError : ""}`}
    >
      <div className={styles.slotInfo}>
        <span className={styles.slotLabel}>{label}</span>
        <span className={styles.slotDesc}>{description}</span>
      </div>
      <div className={styles.slotRight}>
        {file ? (
          <div className={styles.fileResult}>
            {status === "loading" && <span className={styles.spinnerIcon}>⟳</span>}
            {status === "success" && <span className={styles.fileIcon}>✓</span>}
            {status === "error" && <span className={styles.errorIcon}>✕</span>}
            {status === "idle" && <span className={styles.fileIcon}>✓</span>}
            <span className={styles.fileName}>{file.name}</span>
            {status !== "loading" && status !== "success" && (
              <button className={styles.removeBtn} onClick={onRemove}>
                ✕
              </button>
            )}
          </div>
        ) : (
          <button
            className={styles.uploadBtn}
            onClick={() => inputRef.current?.click()}
          >
            Pilih File
          </button>
        )}
        <input
          type="file"
          accept=".csv,.xlsx,.xls"
          style={{ display: "none" }}
          onChange={onFileChange}
          ref={inputRef}
        />
      </div>
    </div>
  );
}

export default function UpdateData({ onBack, onSuccess }: Props) {
  // ── Bank: stock price ──
  const [bankStockStatus, setBankStockStatus] = useState<SlotStatus>("idle");
  const [bankStockMsg, setBankStockMsg] = useState<string | null>(null);

  // ── Bank: fundamental ──
  const [bankFundFile, setBankFundFile] = useState<File | null>(null);
  const [bankFundStatus, setBankFundStatus] = useState<SlotStatus>("idle");
  const [bankFundMsg, setBankFundMsg] = useState<string | null>(null);
  const bankFundRef = useRef<HTMLInputElement>(null);

  // ── OilGas: stock price ──
  const [oilStockStatus, setOilStockStatus] = useState<SlotStatus>("idle");
  const [oilStockMsg, setOilStockMsg] = useState<string | null>(null);

  // ── OilGas: fundamental ──
  const [oilFundFile, setOilFundFile] = useState<File | null>(null);
  const [oilFundStatus, setOilFundStatus] = useState<SlotStatus>("idle");
  const [oilFundMsg, setOilFundMsg] = useState<string | null>(null);
  const oilFundRef = useRef<HTMLInputElement>(null);

  // ── Template download ──
  const [downloadingBank, setDownloadingBank] = useState(false);
  const [downloadingOil, setDownloadingOil] = useState(false);

  // ── Global ──
  const [submitting, setSubmitting] = useState(false);
  const [globalError, setGlobalError] = useState<string | null>(null);

  const filledCount =
    (bankStockStatus === "success" ? 1 : 0) +
    (bankFundFile ? 1 : 0) +
    (oilStockStatus === "success" ? 1 : 0) +
    (oilFundFile ? 1 : 0);

  const canSubmit = filledCount === 4 && !submitting;

  // ── Stock price handlers ──
  const handleBankStock = async () => {
    setBankStockStatus("loading");
    setBankStockMsg("Mengambil data harga saham bank...");
    try {
      const res = await api.triggerUpdateBank();
      setBankStockStatus("success");
      setBankStockMsg(res.message || "Data harga saham Perbankan berhasil diperbarui.");
    } catch {
      setBankStockStatus("error");
      setBankStockMsg("Gagal memperbarui data harga saham Perbankan.");
    }
  };

  const handleOilStock = async () => {
    setOilStockStatus("loading");
    setOilStockMsg("Mengambil data harga saham minyak & gas...");
    try {
      const res = await api.triggerUpdateOilGas();
      setOilStockStatus("success");
      setOilStockMsg(res.message || "Data harga saham Minyak & Gas berhasil diperbarui.");
    } catch {
      setOilStockStatus("error");
      setOilStockMsg("Gagal memperbarui data harga saham Minyak & Gas.");
    }
  };

  // ── Fundamental file handlers ──
  const handleBankFundChange = (e: ChangeEvent<HTMLInputElement>) => {
    setBankFundFile(e.target.files?.[0] ?? null);
    setBankFundStatus("idle");
    setBankFundMsg(null);
    setGlobalError(null);
  };

  const handleBankFundRemove = () => {
    setBankFundFile(null);
    setBankFundStatus("idle");
    setBankFundMsg(null);
    if (bankFundRef.current) bankFundRef.current.value = "";
  };

  const handleOilFundChange = (e: ChangeEvent<HTMLInputElement>) => {
    setOilFundFile(e.target.files?.[0] ?? null);
    setOilFundStatus("idle");
    setOilFundMsg(null);
    setGlobalError(null);
  };

  const handleOilFundRemove = () => {
    setOilFundFile(null);
    setOilFundStatus("idle");
    setOilFundMsg(null);
    if (oilFundRef.current) oilFundRef.current.value = "";
  };

  // ── Template download handlers ──
  const handleDownloadBankTemplate = async () => {
    setDownloadingBank(true);
    try {
      const blob = await api.downloadFundamentalTemplateBank();
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = "template_fundamental_bank.xlsx";
      a.click();
      URL.revokeObjectURL(url);
    } catch {
      setGlobalError("Gagal mengunduh template Bank.");
    } finally {
      setDownloadingBank(false);
    }
  };

  const handleDownloadOilTemplate = async () => {
    setDownloadingOil(true);
    try {
      const blob = await api.downloadFundamentalTemplateOilGas();
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = "template_fundamental_oilgas.xlsx";
      a.click();
      URL.revokeObjectURL(url);
    } catch {
      setGlobalError("Gagal mengunduh template Minyak & Gas.");
    } finally {
      setDownloadingOil(false);
    }
  };

  // ── Submit: upload both fundamentals ──
  const handleSubmit = async () => {
    if (!canSubmit || !bankFundFile || !oilFundFile) return;
    setSubmitting(true);
    setGlobalError(null);

    try {
      // Upload bank fundamental
      setBankFundStatus("loading");
      setBankFundMsg("Mengupload...");
      const bankRes = await api.uploadFundamentalBank(bankFundFile);
      setBankFundStatus("success");
      setBankFundMsg(bankRes.message || "Berhasil diupload.");

      // Upload oilgas fundamental
      setOilFundStatus("loading");
      setOilFundMsg("Mengupload...");
      const oilRes = await api.uploadFundamentalOilGas(oilFundFile);
      setOilFundStatus("success");
      setOilFundMsg(oilRes.message || "Berhasil diupload.");

      // Fetch updated date and return to homepage
      const dateRes = await api.getUpdatedDate();
      onSuccess(dateRes.last_date);
    } catch {
      setGlobalError(
        "Terjadi kesalahan saat submit. Periksa koneksi dan coba lagi."
      );
      if (bankFundStatus !== "success") {
        setBankFundStatus("error");
        setBankFundMsg("Gagal mengupload.");
      }
      if (oilFundStatus !== "success") {
        setOilFundStatus("error");
        setOilFundMsg("Gagal mengupload.");
      }
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className={styles.page}>
      {/* Header */}
      <header className={styles.header}>
        <div className={styles.headerLeft}>
          <button className={styles.backBtn} onClick={onBack}>
            ← Kembali
          </button>
        </div>
        <div className={styles.headerCenter}>
          <h1 className={styles.title}>UPDATE DATA</h1>
          <p className={styles.subtitle}>
            Perbarui data harga saham dan upload data fundamental per sektor
          </p>
        </div>
        <div className={styles.headerRight} />
      </header>

      <div className={styles.tabDivider} />

      <main className={styles.main}>
        <div className={styles.uploadGrid}>

          {/* ══ SEKTOR PERBANKAN ══ */}
          <div className={styles.sectionCard}>
            <div className={styles.sectionHeader}>
              <span className={styles.sectionBadge}>Perbankan</span>
              <h2 className={styles.sectionTitle}>Sektor Perbankan</h2>
            </div>

            {/* Stock price */}
            <div className={styles.subSection}>
              <p className={styles.subSectionTitle}>① Harga Saham</p>
              <p className={styles.sectionDesc}>
                Tarik data harga saham terbaru sektor Perbankan secara otomatis.
              </p>
              <div className={styles.autoUpdateBox}>
                {bankStockStatus === "idle" && (
                  <button
                    className={styles.autoUpdateBtn}
                    onClick={handleBankStock}
                  >
                    ↻ Tarik Data Harga Bank
                  </button>
                )}
                <StatusRow
                  status={bankStockStatus}
                  msg={bankStockMsg}
                  onRetry={
                    bankStockStatus !== "idle"
                      ? () => {
                          setBankStockStatus("idle");
                          setBankStockMsg(null);
                        }
                      : undefined
                  }
                />
              </div>
            </div>

            <div className={styles.subDivider} />

            {/* Fundamental */}
            <div className={styles.subSection}>
              <p className={styles.subSectionTitle}>② Data Fundamental</p>
              <p className={styles.sectionDesc}>
                Upload data fundamental Perbankan (.xlsx / .csv).
              </p>
              <button
                className={styles.templateBtn}
                onClick={handleDownloadBankTemplate}
                disabled={downloadingBank}
              >
                {downloadingBank ? "⟳ Mengunduh..." : "↓ Download Template Bank"}
              </button>
              <FileSlot
                label="File Fundamental Perbankan"
                description="Data fundamental sektor Perbankan (.xlsx / .csv)"
                file={bankFundFile}
                status={bankFundStatus}
                inputRef={bankFundRef}
                onFileChange={handleBankFundChange}
                onRemove={handleBankFundRemove}
              />
              <StatusRow status={bankFundStatus} msg={bankFundMsg} />
            </div>
          </div>

          {/* ══ SEKTOR MINYAK & GAS ══ */}
          <div className={styles.sectionCard}>
            <div className={styles.sectionHeader}>
              <span className={`${styles.sectionBadge} ${styles.badgeOilgas}`}>
                Minyak & Gas
              </span>
              <h2 className={styles.sectionTitle}>Minyak dan Gas Bumi</h2>
            </div>

            {/* Stock price */}
            <div className={styles.subSection}>
              <p className={styles.subSectionTitle}>① Harga Saham</p>
              <p className={styles.sectionDesc}>
                Tarik data harga saham terbaru sektor Minyak dan Gas Bumi secara
                otomatis.
              </p>
              <div className={styles.autoUpdateBox}>
                {oilStockStatus === "idle" && (
                  <button
                    className={`${styles.autoUpdateBtn} ${styles.autoUpdateBtnOil}`}
                    onClick={handleOilStock}
                  >
                    ↻ Tarik Data Harga Minyak & Gas
                  </button>
                )}
                <StatusRow
                  status={oilStockStatus}
                  msg={oilStockMsg}
                  onRetry={
                    oilStockStatus !== "idle"
                      ? () => {
                          setOilStockStatus("idle");
                          setOilStockMsg(null);
                        }
                      : undefined
                  }
                />
              </div>
            </div>

            <div className={styles.subDivider} />

            {/* Fundamental */}
            <div className={styles.subSection}>
              <p className={styles.subSectionTitle}>② Data Fundamental</p>
              <p className={styles.sectionDesc}>
                Upload data fundamental Minyak dan Gas Bumi (.xlsx / .csv).
              </p>
              <button
                className={styles.templateBtn}
                onClick={handleDownloadOilTemplate}
                disabled={downloadingOil}
              >
                {downloadingOil
                  ? "⟳ Mengunduh..."
                  : "↓ Download Template Minyak & Gas"}
              </button>
              <FileSlot
                label="File Fundamental Minyak & Gas"
                description="Data fundamental sektor Minyak dan Gas Bumi (.xlsx / .csv)"
                file={oilFundFile}
                status={oilFundStatus}
                inputRef={oilFundRef}
                onFileChange={handleOilFundChange}
                onRemove={handleOilFundRemove}
              />
              <StatusRow status={oilFundStatus} msg={oilFundMsg} />
            </div>
          </div>
        </div>

        {/* Progress — 4 dots */}
        <div className={styles.progressBar}>
          <div
            className={`${styles.progressDot} ${bankStockStatus === "success" ? styles.progressDotFilled : ""}`}
            title="Harga Saham Bank"
          />
          <div
            className={`${styles.progressDot} ${bankFundFile ? styles.progressDotFilled : ""}`}
            title="Fundamental Bank"
          />
          <div
            className={`${styles.progressDot} ${oilStockStatus === "success" ? styles.progressDotFilled : ""}`}
            title="Harga Saham Minyak & Gas"
          />
          <div
            className={`${styles.progressDot} ${oilFundFile ? styles.progressDotFilled : ""}`}
            title="Fundamental Minyak & Gas"
          />
          <span className={styles.progressText}>
            {filledCount} / 4 langkah siap
          </span>
        </div>

        {/* Global error */}
        {globalError && <div className={styles.errorMsg}>{globalError}</div>}

        {/* Actions */}
        <div className={styles.actions}>
          <button
            className={styles.cancelBtn}
            onClick={onBack}
            disabled={submitting}
          >
            Batal
          </button>
          <button
            className={`${styles.submitBtn} ${!canSubmit ? styles.submitDisabled : ""}`}
            onClick={handleSubmit}
            disabled={!canSubmit}
            title={
              !canSubmit ? "Lengkapi semua langkah terlebih dahulu" : undefined
            }
          >
            {submitting ? (
              <span className={styles.loadingSpinner}>⟳ Memproses...</span>
            ) : (
              <>
                Submit & Update Data <span>↑</span>
              </>
            )}
          </button>
        </div>

        {!canSubmit && !submitting && (
          <p className={styles.hintText}>
            * Tarik data harga saham dan upload file fundamental untuk kedua
            sektor sebelum submit
          </p>
        )}
      </main>
    </div>
  );
}
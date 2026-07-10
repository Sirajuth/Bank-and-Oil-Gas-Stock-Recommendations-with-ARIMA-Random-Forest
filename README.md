# Bank and Oil-Gas Stock Recommendation System using Hybrid Random Forest & ARIMA

## Deskripsi Singkat
Sistem otomatis ini dirancang untuk menganalisis, mengelompokkan, dan memprediksi saham sektor perbankan dan energi (minyak & gas). Sistem menggabungkan backend FastAPI, frontend Next.js, model machine learning Random Forest, dan pipeline ARIMA untuk menghasilkan rekomendasi saham.

## Arsitektur Sistem
- **Frontend**: Aplikasi Next.js di dalam folder `frontend/` untuk tampilan antarmuka, permintaan API, dan visualisasi hasil rekomendasi.
- **Backend**: FastAPI pada `backend/app/` yang menyediakan endpoint untuk upload data, update harga, prediksi ticker, backtest, dan rekomendasi saham.
- **ML Models**: Model Random Forest tersimpan di `backend/app/models/` untuk setiap sektor, sedangkan fungsi ARIMA ada di `backend/app/services/arima_engine.py`.
- **Data Storage**: Data historis dan terbaru berada di `backend/app/storage/`, termasuk harga, fundamental, history, dan data pelatihan (training datasets).

## Folder Struktur Utama
- `backend/app/` - source code backend FastAPI.
- `backend/app/models/` - model Random Forest untuk `bank/` dan `oilgas/`.
- `backend/app/storage/` - data CSV yang dipakai oleh backend.
- `frontend/` - aplikasi Next.js untuk UI.

## Catatan Data
- Saat ini data disimpan dalam format CSV di `backend/app/storage/`.
- File database Excel tidak ada di repositori ini, tetapi `openpyxl` telah ditambahkan di dependency agar kompatibilitas Excel dapat ditangani di masa depan.

## Instalasi dan Setup Lokal
### Backend
1. Pastikan Python 3.11+ terpasang.
2. Jalankan:
   ```bash
   python -m venv venv
   source venv/Scripts/activate        # Windows
   # atau
   source venv/bin/activate            # macOS/Linux
   pip install -r backend/requirements.txt
   ```
3. Jalankan backend:
   ```bash
   uvicorn backend.app.main:app --reload --host 0.0.0.0 --port 8000
   ```
4. Backend akan tersedia di `http://localhost:8000`.

### Frontend
1. Masuk ke folder frontend:
   ```bash
   cd frontend
   ```
2. Install paket Node:
   ```bash
   npm install
   ```
3. Jalankan dev server:
   ```bash
   npm run dev
   ```
4. Buka browser pada `http://localhost:3000`.

## Menghubungkan Frontend dan Backend
- Pastikan backend berjalan di `http://localhost:8000`.
- Frontend akan memanggil endpoint API untuk mendapatkan data rekomendasi, prediksi, backtest, dan update.

## Dependency
- Python backend dependencies ada di `backend/requirements.txt`.
- Frontend dependencies ada di `frontend/package.json`.

## Komponen Utama
- `backend/app/routers/` - endpoint FastAPI.
- `backend/app/services/` - logika ARIMA, pipeline, dan engine keuangan.
- `backend/app/core/model_loader.py` - loader model machine learning.
- `frontend/components/` - komponen UI Next.js.

## Catatan Tambahan
- `frontend/.git/` adalah repositori Git internal frontend dan tidak disertakan dalam repositori root yang baru.
- Pastikan folder `backend/app/storage/` berisi file CSV yang diperlukan sebelum menjalankan backend.

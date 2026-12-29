# Dashboard Pendakian Gunung Slamet 2024–2025

Dashboard Streamlit read-only untuk KPI dan hasil modeling dari Star Schema
`pendakian_gn_slamet`. Data bersifat sintetis/simulasi untuk pembelajaran, bukan
data resmi BKSDA. Semua visual dibuat dengan Plotly bergaya netral; halaman ini
tidak menampilkan tabel data mentah.

**Single source of truth adalah MySQL.** Dashboard membaca view
`V_AKTIVITAS_PENDAKIAN` dan `V_IDENTITAS_PENDAKI` langsung dari MySQL, serta
hasil modeling dari database terpisah `pendakian_gn_slamet_model`. CSV root
hanya artefak ekspor dan tidak pernah dibaca dashboard.

## Cara menjalankan

Dari folder `tubes/dashboard`:

```powershell
pip install -r requirements.txt
python -m streamlit run app.py
```

Atau klik dua kali `run_dashboard.bat`. Browser terbuka di `http://localhost:8501`.

Koneksi MySQL dapat diatur lewat environment variable (default di bawah):

| Variabel | Default |
|---|---|
| `SLAMET_DB_HOST` | `localhost` |
| `SLAMET_DB_USER` | `root` |
| `SLAMET_DB_PASSWORD` | kosong |
| `SLAMET_DB_PORT` | `3306` |
| `SLAMET_DB_NAME` | `pendakian_gn_slamet` |
| `SLAMET_MODEL_DB` | `pendakian_gn_slamet_model` |

## Menu

| Menu | Isi |
|---|---|
| Ringkasan | KPI lintas dua view: tren bulanan, pemula per jalur, kelompok umur, tujuan pendakian, insight otomatis |
| KPI Pendakian | 5 tab: Volume & tren; Pendapatan; Operasional & ketepatan waktu; Jalur & produk; Kalender & libur |
| KPI Pendaki | Umur, gender, pengalaman × peran, jenis identitas ketua, kota asal, kontak darurat |
| Modeling & Prediksi | Dua model 2026–2027 dari MySQL: prediksi permintaan harian per jalur (LightGBM Poisson) dan pendapatan bulanan per jalur (Ridge + interval 80%), lengkap dengan evaluasi, fitur penting, dan metadata |

Setiap halaman KPI memiliki filter sendiri di bawah judul. Filter kosong menampilkan
pesan yang jelas, bukan error.

## Sumber data (read-only)

- MySQL `pendakian_gn_slamet.V_AKTIVITAS_PENDAKIAN`: 57.167 rombongan × 45 kolom
- MySQL `pendakian_gn_slamet.V_IDENTITAS_PENDAKI`: 114.594 keikutsertaan × 15 kolom
- MySQL `pendakian_gn_slamet_model`: `MODEL_PREDIKSI_HARIAN` (2.920),
  `MODEL_PREDIKSI_BULANAN` (96), `MODEL_EVALUASI` (56), `MODEL_RINGKASAN` (16),
  `MODEL_METADATA` (20), `MODEL_FITUR_PENTING` (24)
- `data/kalender_indonesia_2024_2026.xlsx`: kalender referensi. Sheet
  `kalender_2024_2026` dipakai dashboard untuk KPI 2024–2025; modeling juga
  memakai sheet `kalender_2027` sebagai data sekunder fitur 2026–2027

Kedua view dibentuk otomatis di akhir ETL oleh `star_schema/buat_view_edm.py`.
CSV root dihasilkan dari view tersebut oleh `../ekspor_edm.py` sebagai artefak
pertukaran data:

```powershell
cd ..
python ekspor_edm.py
```

Dashboard hanya membaca MySQL dan workbook kalender; tidak menulis ke database
maupun file, dan tidak mengubah `etl_pentaho/`, `star_schema/`, atau CSV.

## Cache dan penanganan error

- Semua query dibungkus `st.cache_data` dengan TTL 300 detik. Klik
  **Muat ulang data** di sidebar untuk membersihkan cache dan mengambil data
  terbaru setelah ETL atau modeling dijalankan ulang.
- Jika MySQL tidak dapat dihubungi, dashboard menampilkan pesan error yang jelas
  dan berhenti (`st.stop()`) **tanpa fallback ke CSV**.
- Jika database/tabel hasil modeling belum ada, halaman Modeling menampilkan
  pesan untuk menjalankan `modeling/run_modeling.py`, juga tanpa fallback CSV.

## Struktur

```
dashboard/
  app.py                     # sidebar navigasi, tombol muat ulang cache, dispatch halaman
  core/
    theme.py                 # palet, warna kategori, CSS
    loader.py                # query view MySQL + tabel modeling (cached), kalender workbook
    fmt.py                   # format angka/persen/rupiah Indonesia
    charts.py                # layout Plotly, tick bulan Indonesia, render
    ui.py                    # header, stat band, insight, empty state
  views/
    ringkasan.py             # menu 1
    pendakian.py             # menu 2 (5 tab)
    pendaki.py               # menu 3
    modeling.py              # menu 4 (dua model dari MySQL)
  data/
    kalender_indonesia_2024_2026.xlsx
  .streamlit/config.toml
  requirements.txt
  run_dashboard.bat
```

## Catatan data penting

- Periode aktivitas: 2 Januari 2024 sampai 31 Desember 2025. Prediksi modeling
  mencakup 2026–2027 dan memakai pola historis + kalender sekunder, bukan data
  aktual 2026–2027.
- Dataset tidak memiliki kolom `status_pendakian` maupun `waktu_turun_aktual`.
  Star schema memakai 10 tabel, dan `FACT_PENDAKIAN` memiliki 16 kolom dengan 10 FK.
- **Tarif seragam Rp 35.000 per pendaki** di semua jalur, jenis, dan tujuan. ARPU
  identik antar segmen, sehingga analisis pendapatan mengikuti volume pendaki.
- **Keterlambatan (molor)** hanya dihitung dari rombongan yang memiliki tanggal turun
  aktual, yaitu 55.883 dari 57.167 rombongan. Sebanyak 1.284 rombongan tanpa tanggal
  aktual tidak dihitung dalam analisis molor.
- **Hari libur** = libur nasional + cuti bersama; hari kerja biasa = bukan keduanya dan
  bukan akhir pekan.
- **`waktu_berangkat`** direvisi ulang (revisi 2) di raw workbook pada 29 Desember 2026
  (generator `star_schema/perbarui_waktu_berangkat.py`, seed 20261230) mengikuti jenis
  pendakian, dengan menit diacak 1–59 kecuali 30 sehingga tidak ada waktu bulat:
  tektok 60,2% dini 01.00–03.59 lalu 12,0% jam 04–05, 15,0% pagi 09–11, 6,8%
  siang–sore, 3,0% malam; trail run 54,8% dini 01–03, 11,9% jam 04–05, 18,8% pagi
  09–11, 6,7% siang–sore, 2,8% malam; camping 39,7% pagi 09–11 + 38,0% siang–sore
  (pagi–sore dominan), 4,1% malam; observasi 44,8% pagi 09–11 + 32,6% siang–sore,
  2,9% malam. Kolom lain dan seluruh agregat tidak berubah.
- **Kota asal** diambil dari teks alamat setelah koma terakhir; sebagian kecil alamat
  tidak terbaca.
- **Jenis identitas** pada dataset identitas adalah identitas ketua rombongan.

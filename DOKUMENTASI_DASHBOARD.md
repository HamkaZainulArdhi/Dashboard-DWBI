# Dokumentasi Dashboard Pendakian Gunung Slamet

**Fokus: KPI dan Modeling Data**

Dokumen ini menjelaskan isi dashboard Pendakian Gunung Slamet dari sisi pembaca:
angka KPI yang ditampilkan, cara membacanya, dan hasil dua model prediksi
2026–2027. Penjelasan sengaja dibuat sederhana; detail teknis implementasi ada
di `dashboard/README.md` dan `modeling/README.md`.

> Data bersifat sintetis/simulasi untuk pembelajaran, bukan data resmi BKSDA.

---

## 1. Sekilas tentang dashboard

Dashboard menampilkan aktivitas pendakian Gunung Slamet periode **2024–2025**
dan prediksi **2026–2027** untuk **4 jalur**: Bambangan, Dipajaya, Permadi Guci,
dan Baturraden.

- **Data utama** dibaca langsung dari database MySQL `pendakian_gn_slamet`:
  - `V_AKTIVITAS_PENDAKIAN` — **57.167 rombongan** pendakian.
  - `V_IDENTITAS_PENDAKI` — **114.594 keikutsertaan** pendaki.
- **Hasil prediksi** dibaca dari database MySQL `pendakian_gn_slamet_model`.
- **Kalender hari libur** (workbook Excel) dipakai sebagai data pelengkap.
- CSV di folder utama hanya merupakan hasil ekspor; dashboard tidak membacanya.

Angka pada dashboard bersifat *read-only*: pembaca tidak bisa mengubah data dari
dashboard. Jika filter diubah, KPI, grafik, dan insight otomatis menyesuaikan
filter tersebut.

---

## 2. KPI di setiap menu

Dashboard memiliki empat menu di sidebar: **Ringkasan**, **KPI Pendakian**,
**KPI Pendaki**, dan **Modeling & Prediksi**.

### 2.1 Ringkasan

Menampilkan gambaran utama seluruh periode **2024–2025** dengan filter Tahun dan
Jalur.

| KPI | Nilai | Arti |
|---|---:|---|
| Rombongan pendakian | **57.167** | Jumlah rombongan yang berangkat |
| Total pendapatan | **Rp 4,01 M** | Akumulasi tagihan seluruh rombongan |
| Keikutsertaan pendaki | **114.594** | Jumlah pendaki dalam seluruh rombongan |
| Pendaki unik | **84.045** | Orang berbeda yang pernah mendaki (1,36× per orang) |
| Rata-rata rombongan | **2,0 orang** | Anggota per pendakian |
| Pemula | **23,9%** | Porsi keikutsertaan dengan pengalaman mendaki "Belum" |

**KPI utama vs target** (target tahunan, dihitung dari data terfilter):

| KPI | Realisasi 2025 | Target | Status |
|---|---:|---:|---|
| Pertumbuhan jumlah rombongan | **+1,90%** | +1,5% | Tercapai |
| Pertumbuhan pendapatan | **+2,33%** | +2,0% | Tercapai |
| Collection rate | **99,05%** | ≥98,0% | Tercapai |
| Ketepatan waktu turun | **85,53%** | ≥90,0% | Belum |
| Pendaki kembali ke jalur | **15,59%** | ≥10,0% | Tercapai |

Dengan filter default 2024–2025, collection rate menjadi 99,01% dan ketepatan waktu
85,46%. Rombongan molor tidak lagi menjadi kartu tersendiri karena merupakan komplemen
ketepatan waktu (molor = 100% − tepat waktu); angkanya ditampilkan pada keterangan
kartu ketepatan waktu (molor 14,54% untuk filter default, 14,47% untuk 2025, batas
≤10%). Porsi pemula tidak lagi menjadi KPI bertarget dan tetap tampil sebagai
statistik profil pendaki.

Pertumbuhan selalu membandingkan tahun terakhir yang dipilih dengan tahun sebelumnya;
jika tahun sebelumnya tidak tersedia (misalnya hanya 2024), status pertumbuhan
ditampilkan "Tidak tersedia". **Pendaki kembali ke jalur** adalah porsi pendaki unik
yang mendaki lebih dari satu kali dalam tahun terakhir yang dipilih (2024: 15,32%;
2025: 15,59%; dihitung pada cakupan filter). Angka target dapat diubah di konstanta
`KPI_TARGET` pada `views/ringkasan.py`.

Grafik dan info pendukung:

- **Tren pendakian bulanan**: naik-turun sepanjang tahun. Puncak kepadatan
  terjadi pada **Juli 2025** (3.133 rombongan); titik terendah **Januari 2024**
  (1.561 rombongan).
- **Pemula di setiap jalur**: membandingkan porsi pendaki berpengalaman dan
  pemula di keempat jalur.
- **Kelompok umur pendaki**: kelompok **20–29 tahun** paling dominan
  (**64.434 keikutsertaan; 56,2%**).
- **Tujuan pendakian**: wisata **25.084** (43,9%), olahraga **24.025** (42,0%),
  penelitian **8.058** (14,1%).
- **Insight otomatis**: menyoroti jalur teramai, porsi pemula, puncak kepadatan,
  dan tarif seragam Rp 35.000 per pendaki.

### 2.2 KPI Pendakian

Memiliki filter Tahun, Jalur, dan Jenis pendakian, lalu terbagi menjadi lima tab.

#### Tab 1 — Volume & tren

| KPI | Nilai | Arti |
|---|---:|---|
| Total pendakian | **57.167** | Jumlah rombongan/aktivitas |
| Total pendaki | **114.594** | Total anggota seluruh rombongan |
| Rata-rata durasi | **1,6 hari** | Rencana lama pendakian |
| Rata-rata rombongan | **2,0 orang** | Anggota per rombongan |

Grafik: tren bulanan pendakian & pendaki, pertumbuhan tahunan, musiman sepanjang
tahun, dan durasi rencana. Pertumbuhan 2024 → 2025: rombongan **28.315 → 28.852
(+1,9%)**, pendapatan **Rp 1,98 M → Rp 2,03 M (+2,3%)**.

#### Tab 2 — Pendapatan

| KPI | Nilai | Arti |
|---|---:|---|
| Total pendapatan | **Rp 4,01 M** | Akumulasi seluruh tagihan |
| Collection rate | **99,0%** | Porsi tagihan berstatus Lunas |
| Tunggakan | **Rp 12.215.000** | Belum lunas, 171 rombongan (0,3%) |
| Dikembalikan | **Rp 27.685.000** | Refund, 395 rombongan (0,7%) |
| Rata-rata per rombongan | **Rp 70.159** | Nilai tagihan per rombongan |

Grafik: pendapatan bulanan, status pembayaran, metode pembayaran (Tunai 23.829;
Transfer 18.068; QRIS 15.270), pendapatan per jalur, per jenis pendakian, dan
per tujuan.

**Catatan tarif:** tarif per pendaki seragam **Rp 35.000** untuk semua jalur,
jenis, dan tujuan. Karena itu pendapatan per pendaki sama di semua segmen;
perbedaan pendapatan antar segmen hanya berasal dari jumlah pendaki.

#### Tab 3 — Operasional & ketepatan waktu

| KPI | Nilai | Arti |
|---|---:|---|
| Rombongan dengan tanggal aktual | **55.883** (97,8%) | Punya tanggal turun aktual |
| Tanpa tanggal aktual | **1.284** | Tidak dihitung dalam analisis molor |
| Rombongan molor | **14,5%** (8.127) | Turun lebih lambat dari rencana |
| Tepat waktu atau lebih awal | **85,5%** (47.756) | Turun tidak melewati rencana |
| Rata-rata molor | **1,2 hari** | Hanya untuk rombongan yang molor |

Grafik: ketepatan waktu turun (lebih awal, tepat waktu, molor 1 hari, molor
2+ hari) dan **pola jam keberangkatan** per jam. Jam tersibuk adalah **02.00**
(9.081 rombongan; 15,9%). Pola saat ini: tektok dan trail run mayoritas
berangkat dini hari (01.00–03.59);
camping dan observasi mayoritas pagi–sore; malam hari paling jarang. Menit
keberangkatan bervariasi (tidak selalu bulat).

#### Tab 4 — Jalur & produk

| KPI | Nilai | Arti |
|---|---:|---|
| Jalur teramai | **Bambangan** | 25.777 rombongan (45,1%) |
| Jenis terbanyak | **Tektok** | 26.495 rombongan (46,3%) |
| Tujuan utama | **Wisata** | 25.084 rombongan (43,9%) |
| Ketua repeat order | **7.532** | 15,4% dari 48.792 ketua memimpin >1 kali |

Sebaran pendukung:

| Jalur | Rombongan | Porsi |
|---|---:|---:|
| Bambangan | 25.777 | 45,1% |
| Dipajaya | 14.373 | 25,1% |
| Permadi Guci | 10.269 | 18,0% |
| Baturraden | 6.748 | 11,8% |

| Jenis pendakian | Rombongan | Porsi |
|---|---:|---:|
| tektok | 26.495 | 46,3% |
| camping | 18.577 | 32,5% |
| trail run | 9.935 | 17,4% |
| observasi | 2.160 | 3,8% |

Grafik: pendaki berulang di tiap jalur, jenis pendakian, tujuan pendakian, dan
berapa kali ketua memimpin.

#### Tab 5 — Kalender & libur

| KPI | Nilai | Arti |
|---|---:|---|
| Lift hari libur | **2,5×** | Rata-rata rombongan/hari libur dibanding hari kerja biasa |
| Rombongan per hari libur | **125,5** | Rata-rata/hari; 56 hari libur nasional + cuti bersama |
| Akhir pekan | **132,3** | Rata-rata/hari; 199 hari |
| Hari kerja biasa | **50,1** | Rata-rata/hari; 475 hari |

Catatan kalender:

- Periode kalender **730 hari** (2 Januari 2024–31 Desember 2025).
- Hanya **1 tanggal** tanpa pendakian.
- Hari libur dan akhir pekan menyerap **58,4%** keberangkatan.
- Tanggal teramai: **5 April 2025** dengan **247 rombongan** (akhir pekan).

Grafik: ritme mingguan, jenis hari, kalender harian per tahun (heatmap), dan
delapan tanggal paling ramai.

### 2.3 KPI Pendaki

Menampilkan profil pendaki dengan filter Tahun, Jalur, Peran, dan Pengalaman.

| KPI | Nilai | Arti |
|---|---:|---|
| Keikutsertaan | **114.594** | Baris pendaki dalam seluruh pendakian |
| Pendaki unik | **84.045** | Orang berbeda (1,36× per orang) |
| Rata-rata umur | **28,3 tahun** | Rentang umur 10–78 tahun |
| Pemula | **23,9%** | Pengalaman mendaki "Belum" |
| Kelompok umur terbesar | **20–29 tahun** | 64.434 keikutsertaan (56,2%) |

Fakta pendukung:

- **24.491 pendaki** ikut lebih dari satu kali; maksimum **7 kali**.
- Komposisi gender: **Laki-laki 59,4%**, **Perempuan 40,6%**.
- Pengalaman: **Pernah 76,1%**, **Belum 23,9%**.
- Identitas ketua: KTP 85.547; SIM 20.804; Paspor 5.617; Kartu Pelajar 2.626.
- Kota asal terbanyak: **Yogyakarta** (5.609), **Semarang** (5.446),
  **Cilacap** (4.761), Bantul (4.646), Tegal (4.642).
- Kontak darurat terbanyak: **Ibu** (26.263), **Ayah** (25.519),
  **Kakak** (10.012), Istri (9.871), Suami (8.586).

Grafik: kelompok umur, komposisi gender per kelompok umur, pengalaman menurut
peran, jenis identitas ketua, sepuluh kota asal terbanyak, dan hubungan dengan
kontak darurat.

### 2.4 Modeling & Prediksi

Halaman ini menampilkan **dua model prediksi 2026–2027**. Latar belakang data:
pola historis 2024–2025 dari MySQL, ditambah kalender workbook sebagai data
sekunder untuk 2026–2027. Hasil dibaca langsung dari database
`pendakian_gn_slamet_model`.

#### KPI utama di bagian atas

| KPI | Nilai | Arti |
|---|---:|---|
| Model terlatih | **2** | Permintaan harian dan pendapatan bulanan |
| Rombongan 2026 | **30.713** | Total prediksi permintaan harian |
| Rombongan 2027 | **31.024** | Total prediksi permintaan harian |
| Pendapatan 2026 | **Rp 1,97 M** | Interval 80%: Rp 1,56–2,38 M |
| Pendapatan 2027 | **Rp 1,89 M** | Interval 80%: Rp 1,37–2,40 M |
| Waktu latih | **29 Des 2026 pukul 11.26** | Waktu terakhir model dilatih |

Halaman terbagi menjadi tiga tab.

#### Tab 1 — Permintaan harian per jalur

**Yang diprediksi:** jumlah rombongan yang berangkat pada suatu tanggal di tiap
jalur, untuk seluruh hari pada 2026–2027 (4 jalur × 730 hari = **2.920
prediksi**).

**Model utama:** LightGBM dengan pendekatan Poisson. **Pembanding:** seasonal
naive 7 hari (nilai 7 hari sebelumnya) dan Prophet per jalur. Evaluasi
menggunakan data latih 2024 dan data uji 2025; makin kecil MAE/RMSE, makin baik.

| Jalur | LightGBM (utama) | Seasonal naive 7 hari | Prophet |
|---|---:|---:|---:|
| Bambangan | **8,11** | 10,83 | 35,27 |
| Dipajaya | **5,13** | 6,81 | 15,52 |
| Permadi Guci | **4,73** | 5,42 | 9,60 |
| Baturraden | **2,78** | 4,07 | 6,80 |

*Angka tabel adalah MAE (rata-rata kesalahan absolut) dalam rombongan per hari.*

LightGBM lebih akurat dibanding kedua pembanding di **4 dari 4 jalur**.

**Hasil prediksi per jalur:**

| Jalur | 2026 | 2027 |
|---|---:|---:|
| Bambangan | 13.628 | 13.381 |
| Dipajaya | 7.270 | 7.410 |
| Permadi Guci | 6.130 | 6.523 |
| Baturraden | 3.685 | 3.710 |
| **Total** | **30.713** | **31.024** |

Total prediksi 2027 naik sekitar **1,0%** dibanding 2026.

**Isi tab:** grafik prediksi permintaan bulanan per jalur (aktual 2024–2025 vs
prediksi 2026–2027), grafik evaluasi MAE per jalur, grafik prediksi tahunan per
jalur, dan insight otomatis.

#### Tab 2 — Pendapatan bulanan per jalur

**Yang diprediksi:** total pendapatan bulanan per jalur, untuk Januari 2026–
Desember 2027 (4 jalur × 24 bulan = **96 prediksi**).

**Model utama:** Ridge dengan fitur kalender dan data masa lalu (lag).
**Pembanding:** seasonal naive 12 bulan, Prophet per jalur, dan ETS/Holt-Winters.
Evaluasi memakai *rolling-origin* Januari–Desember 2025: setiap bulan diuji
dengan model yang hanya tahu data sebelumnya. Metrik utama: MAPE dan MAE.

| Jalur | Ridge (utama) | Seasonal naive 12 bulan | Prophet | ETS/Holt-Winters |
|---|---:|---:|---:|---:|
| Bambangan | **7,71%** | 8,38% | 19,92% | 23,92% |
| Dipajaya | **8,95%** | 10,34% | 20,40% | 21,37% |
| Permadi Guci | 11,06% | **10,63%** | 20,42% | 22,61% |
| Baturraden | 16,40% | **11,08%** | 18,26% | 17,72% |

*Angka tabel adalah MAPE (rata-rata kesalahan persentase) 2025; makin kecil
makin baik.*

Ridge menang di **2 dari 4 jalur** (Bambangan, Dipajaya) dan mengalahkan
Prophet/ETS di semua jalur. Seasonal naive 12 bulan masih lebih rendah di
Permadi Guci dan Baturraden — ini ditampilkan apa adanya sebagai batasan model.

**Hasil prediksi per jalur (dengan interval 80%):**

| Jalur | 2026 | Interval 80% 2026 | 2027 | Interval 80% 2027 |
|---|---:|---:|---:|---:|
| Bambangan | Rp 854,6 Jt | Rp 723,6–985,7 Jt | Rp 798,1 Jt | Rp 638,8–957,4 Jt |
| Dipajaya | Rp 497,4 Jt | Rp 402,2–592,7 Jt | Rp 484,7 Jt | Rp 364,0–605,4 Jt |
| Permadi Guci | Rp 369,0 Jt | Rp 278,8–459,2 Jt | Rp 360,5 Jt | Rp 245,9–475,1 Jt |
| Baturraden | Rp 247,6 Jt | Rp 153,4–341,9 Jt | Rp 241,9 Jt | Rp 122,1–361,7 Jt |
| **Total** | **Rp 1,97 M** | **Rp 1,56–2,38 M** | **Rp 1,89 M** | **Rp 1,37–2,40 M** |

**Cara membaca interval 80%:** angka prediksi adalah perkiraan utama; interval
adalah rentang nilai yang wajar (80% keyakinan). Interval makin lebar untuk
jalur dengan riwayat pendapatan yang lebih naik-turun (terlihat paling lebar di
Baturraden) dan untuk tahun yang lebih jauh dari data latih (2027).

**Isi tab:** pilihan jalur (Semua jalur/Bambangan/Dipajaya/Permadi Guci/
Baturraden). Saat satu jalur dipilih, grafik bulanan menampilkan **pita arsir
interval 80%**. Grafik lain: evaluasi MAPE per jalur, pendapatan tahunan per
jalur dengan batang galat interval, dan insight otomatis.

#### Tab 3 — Fitur & metadata

Menampilkan apa yang paling memengaruhi prediksi dan informasi pelatihan model.

- **Fitur penting permintaan harian** (8 teratas): `lag_7`, `lag_14`, `lag_28`,
  `rolling_7`, `lag_21`, `libur`, `hari_ke_minggu`, `long_weekend`.
  Artinya: pola 1–4 minggu sebelumnya serta kalender libur/akhir pekan paling
  menentukan ramainya pendakian.
- **Fitur penting pendapatan bulanan** (8 teratas): `lag_12`, `lag_1`,
  `rolling_3`, `lag_2`, `rolling_6`, `bulan_7` (Juli), `lag_3`, dan penanda
  jalur Baturraden. Artinya: pola tahun lalu, bulan sebelumnya, dan musim
  pertengahan tahun (Juli) paling menentukan pendapatan.
- **Kartu metadata** berisi waktu training, sumber data (view MySQL + kalender
  workbook), periode latih 2024–2025, periode uji harian 2025, periode uji
  bulanan rolling-origin Jan–Des 2025, horizon 2026–2027, model utama harian
  (LightGBM Poisson), model utama bulanan (Ridge alpha=30), interval pendapatan
  80%, dan database hasil `pendakian_gn_slamet_model`.

#### Ringkasan perbandingan model

| Prediksi | Model utama | Pembanding | Metrik evaluasi | Unggul di |
|---|---|---|---|---:|
| Permintaan harian | LightGBM Poisson | Seasonal naive 7 hari, Prophet | MAE, RMSE | 4/4 jalur |
| Pendapatan bulanan | Ridge (kalender + lag) | Seasonal naive 12 bulan, Prophet, ETS/Holt-Winters | MAPE, MAE | 2/4 jalur |

Catatan metodologi singkat:

- Tidak ada pemisahan data acak (*random split*); evaluasi berbasis waktu agar
  adil dan tidak "mengintip" data masa depan.
- Prediksi 2026–2027 dibuat bertahap (rekursif): hasil prediksi bulan/hari
  sebelumnya dipakai sebagai masukan untuk periode berikutnya.
- `waktu_berangkat` tidak dipakai sebagai fitur model, sehingga perubahan pola
  jam keberangkatan tidak mengubah hasil prediksi.

---

## 3. Catatan penting dan keterbatasan

- **Data sintetis/simulasi** untuk pembelajaran; bukan data resmi BKSDA.
- **Prediksi 2026–2027 bukan data aktual.** Angka tersebut adalah skenario
  berbasis pola historis 2024–2025 dan kalender sekunder.
- **Galat bisa terakumulasi** karena prediksi bersifat rekursif; makin jauh
  horizon, makin besar ketidakpastian.
- **Interval 80% hanya tersedia untuk pendapatan bulanan**, belum untuk
  permintaan harian.
- **Tarif seragam Rp 35.000 per pendaki** membuat analisis pendapatan mengikuti
  volume pendaki.
- **Analisis molor** hanya memakai 55.883 rombongan yang memiliki tanggal turun
  aktual; 1.284 rombongan tanpa tanggal aktual tidak dihitung.
- **Hari libur** = libur nasional + cuti bersama. Hari kerja biasa = bukan
  keduanya dan bukan akhir pekan.
- **Kota asal** diambil dari bagian akhir alamat; sebagian kecil alamat tidak
  terbaca.
- **Jenis identitas** pada data pendaki mengikuti identitas ketua rombongan.
- Semua KPI mengikuti filter yang dipilih; angka pada dokumen ini adalah kondisi
  tanpa filter (seluruh data 2024–2025).

---

## 4. Panduan singkat penggunaan

### Membuka dashboard

Dari folder `tubes/dashboard`:

```powershell
python -m streamlit run app.py
```

Atau klik dua kali `run_dashboard.bat`, lalu buka `http://localhost:8501`.

### Menggunakan menu dan filter

1. Pilih menu di **sidebar kiri**.
2. Pilih **filter** (Tahun, Jalur, Jenis, Peran, Pengalaman) di bawah judul
   halaman. Klik pilihan untuk menambah/menghapus; filter kosong akan
   menampilkan pesan "Tidak ada data untuk kombinasi filter ini".
3. Di halaman **Modeling & Prediksi**, pilih tab dan gunakan pilihan jalur untuk
   menampilkan pita interval 80%.
4. Setelah data ETL atau modeling diperbarui, klik **"Muat ulang data"** di
   sidebar untuk mengambil angka terbaru.

### Jika database belum siap

- Jika MySQL tidak dapat dihubungi, dashboard menampilkan pesan error yang jelas
  dan berhenti; dashboard **tidak** memakai CSV sebagai cadangan.
- Jika database hasil modeling belum ada, halaman Modeling meminta menjalankan
  `modeling/run_modeling.py`.

### Alur pembaruan data (ringkas)

1. Perbarui data sumber (jika perlu) dan jalankan ETL
   `etl_pentaho/run_etl_star.bat`.
2. Jalankan `python ekspor_edm.py` untuk memperbarui CSV artefak (opsional untuk
   dashboard).
3. Jalankan `modeling\.venv\Scripts\python.exe modeling\run_modeling.py` untuk
   melatih ulang kedua model.
4. Klik **"Muat ulang data"** di dashboard.

---

*Dokumen ini merangkum tampilan dashboard per 29 Desember 2026. Untuk detail
teknis database, ETL, dan environment, lihat `README.md` di folder
`dashboard/`, `modeling/`, dan `star_schema/`.*

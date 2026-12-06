# Dashboard Kesenjangan Akses Internet Indonesia (2019-2024)

Project UAS mata kuliah Data Visualisasi (Fakultas Ilmu Komputer, Universitas Jember). Dashboard interaktif tiga halaman berbasis Python (Streamlit dan Plotly) untuk menganalisis kesenjangan akses internet antar provinsi dan antara perkotaan dengan perdesaan di Indonesia pada 2019 sampai 2024, serta hubungannya dengan Indeks Pembangunan Manusia (IPM) dan persentase penduduk miskin (P0).

## Keputusan yang Didukung
Menentukan provinsi dan tipe wilayah (perkotaan atau perdesaan) yang perlu diprioritaskan dalam pemerataan infrastruktur telekomunikasi dan literasi digital berdasarkan bukti visual dan statistik.

## Struktur Folder
```text
kesenjangan-internet-indonesia/
  .streamlit/        Konfigurasi tema dasar Streamlit
  app/               Aplikasi Streamlit 3 halaman, komponen Plotly, dan CSS Neo-Brutalis
    assets/          Stylesheet dan font lokal Archivo (.woff2)
    components/      Topbar, hero, filter sidebar, kartu KPI/Bento, dan 8 fungsi grafik Plotly
    views/           Halaman Overview, Analysis, dan Geographic
  dataset/           Data mentah BPS (2 XLSX) dan GeoJSON 38 provinsi
  data_clean/        Dataset final bersih (.csv, .xlsx, pemetaan nama, kualitas data)
  docs/              README, kamus data, laporan kualitas data, draf insight, laporan kerja
  notebooks/         01_cleaning.ipynb dan 02_eksplorasi.ipynb (tereksusi)
  src/               Konfigurasi, cleaning, analisis, validasi, dan generator draf insight
  tests/             Pengujian otomatis AppTest (smoke_app.py)
  requirements.txt   Daftar pustaka Python
```

## Cara Instalasi dan Menjalankan

Jalankan perintah dari folder root proyek (PowerShell):

1. Pasang dependensi:
```powershell
py -m pip install -r requirements.txt
```
2. (Opsional) Bangun ulang dataset bersih dan jalankan validasi:
```powershell
py -m src.cleaning
py -m src.validate
py -m src.insights
```
3. Jalankan pengujian otomatis dashboard:
```powershell
py tests/smoke_app.py
```
4. Jalankan dashboard Streamlit:
```powershell
py -m streamlit run app/streamlit_app.py
```

## Arah Desain Visual dan Prinsip Data Visualization

- **Gaya Neo-Brutalisme (Terang `#F4F0E6` / Gelap `#141413`):** Bingkai solid `2px`, bayangan offset keras tanpa blur, sudut tajam `2px`, serta tipografi lokal luring `Archivo` (400/600/900) dengan `tabular-nums`.
- **Pemisahan UI vs Data:** Kuning (*Sunburst Yellow* `#FFD84D`) khusus untuk elemen antarmuka aktif (tab, *badge*, CTA) dan tidak digunakan untuk menyandikan besaran data.
- **Gradien Perseptual Kontinu (0-100%):** Skala 7-stop ramah buta warna (*Vermilion -> Amber -> Teal -> Biru Kobalt -> Navy*) dipakai seragam pada Choropleth V3, Bar Ranking V2, KPI bar, Regional Pulse, dan Leaderboard.
- **Encoding Okabe-Ito & Double Encoding:** Scatter plot V5 dan V6 memadukan 6 warna kategorikal Okabe-Ito dengan 6 bentuk marker berbeda per wilayah pulau, ditambah garis rata-rata kuadran X dan Y.
- **Baseline Jujur 0% & Progressive Disclosure:** Seluruh grafik batang dan tren persentase dimulai dari 0% untuk menghindari distorsi magnitudo; halaman Analysis dan Geographic memakai tab agar informasi tersaji bertahap.

## Sumber Data dan Atribusi
1. **Persentase Penduduk Berumur 5 Tahun ke Atas yang Mengakses Internet Selama Tiga Bulan Terakhir menurut Provinsi dan Tipe Daerah.** BPS (Susenas), diakses 6 Desember 2026.  
   https://www.bps.go.id/id/statistics-table/2/NjU2IzI=/persentase-penduduk-berumur-5-tahun-ke-atas-yang-mengakses-internet-selama-tiga-bulan-terakhir--menurut-provinsi-dan-tipe-daerah-.html
2. **[Metode Baru] Indeks Pembangunan Manusia (IPM) menurut Provinsi.** BPS (seri SP2010, 2019-2024), diakses 6 Desember 2026.  
   https://www.bps.go.id/id/statistics-table/2/NDk0IzI=/-metode-baru--indeks-pembangunan-manusia-menurut-provinsi.html
3. **Persentase Penduduk Miskin (P0) Menurut Provinsi dan Daerah (Semester 1, Maret).** BPS (Susenas), diakses 6 Desember 2026.  
   https://www.bps.go.id/id/statistics-table/2/MTkyIzI=/persentase-penduduk-miskin--p0--menurut-provinsi-dan-daerah.html
4. **Batas Wilayah 38 Provinsi Indonesia (GeoJSON).** `denyherianto/indonesia-geojson-topojson-maps-with-38-provinces`, lisensi CC BY 4.0, diakses 5 Desember 2026.  
   https://github.com/denyherianto/indonesia-geojson-topojson-maps-with-38-provinces

Data diolah kelompok untuk keperluan akademik. Tidak menyiratkan dukungan atau afiliasi resmi dari BPS.

## Keterbatasan Utama
- 4 provinsi DOB Papua belum memiliki data terpisah untuk Akses Internet dan Kemiskinan pada 2019 sampai 2023 (terisi penuh di 2024), sedangkan IPM sudah terisi sejak 2022.
- Pada scatter IPM vs Internet (V5) tahun 2022 dan 2023, `PAPUA` dan `PAPUA BARAT` dikecualikan sementara (`n = 32`) agar cakupan wilayah sebanding.
- Data `KEP. RIAU` tahun 2022 pada tabel Internet sumber BPS mencatat anomali matematis (`Perkotaan 85,00%`, `Perdesaan 94,95%`, `Total 82,40%`); angka dipertahankan apa adanya dengan flag dan catatan kaki.
- Data Kemiskinan hanya memakai `Semester 1 (Maret)` karena periode September 2023 kosong di sumber BPS.
- Korelasi linier pada scatter plot tidak membuktikan hubungan sebab akibat, dan proporsi jumlah provinsi tidak sama dengan proporsi penduduk.

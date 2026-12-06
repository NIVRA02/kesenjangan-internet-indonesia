# Dashboard Kesenjangan Akses Internet Indonesia (2019-2024)

Project UAS mata kuliah Data Visualisasi (Fakultas Ilmu Komputer, Universitas Jember). Dashboard interaktif tiga halaman berbasis Python (Streamlit dan Plotly) untuk menganalisis kesenjangan akses internet antar provinsi dan antara perkotaan dengan perdesaan di Indonesia pada 2019 sampai 2024, serta hubungannya dengan Indeks Pembangunan Manusia (IPM) dan persentase penduduk miskin (P0).

## Keputusan yang Didukung
Menentukan provinsi dan tipe wilayah (perkotaan atau perdesaan) yang perlu diprioritaskan dalam pemerataan infrastruktur telekomunikasi dan literasi digital berdasarkan bukti visual dan statistik.

## Struktur Folder
```text
Projek Akhir\
  dataset\                       Data mentah BPS (2 XLSX) dan GeoJSON 38 provinsi (tidak diubah)
  data_clean\                    Dataset final bersih (.csv, .xlsx, pemetaan nama, kualitas data)
  src\                           Konfigurasi, cleaning, analisis, validasi, dan generator draf insight
  notebooks\                     01_cleaning.ipynb dan 02_eksplorasi.ipynb (tereksusi)
  app\                           Aplikasi Streamlit 3 halaman, komponen grafik Plotly, dan CSS tema
  tests\                         Pengujian otomatis AppTest (smoke_app.py)
  docs\                          README, kamus data, laporan kualitas data, draf insight, laporan kerja
  requirements.txt               Daftar pustaka Python
```

## Cara Instalasi dan Menjalankan

Jalankan perintah dari folder root `D:\KULLIAH\Data Visualization\Projek Akhir` (PowerShell):

1. Pasang dependensi:
```powershell
python -m pip install -r requirements.txt
```
2. Bangun ulang dataset bersih dan jalankan validasi:
```powershell
python -m src.cleaning
python -m src.validate
```
3. Hasilkan ulang draf insight otomatis:
```powershell
python -m src.insights
```
4. Jalankan dashboard Streamlit:
```powershell
python -m streamlit run app/streamlit_app.py
```

## Arah Desain Visual (Design Read, 3 Dial, dan Alasan)
`Reading this as: Interactive public-data dashboard for university evaluators and regional policy readers, in a gallery-dark minimalist style adapted from Botanical Point-Lines Studio, dial ENERGY 2 / RHYTHM 2 / MOTION 1.`

Alasan satu baris tiap keputusan visual utama:
- **Tema Gelap default + toggle Terang:** Mengikuti referensi studio gelap pengguna agar peta 38 provinsi dan garis biru-oranye menjadi fokus tunggal tanpa silau, sekaligus menyediakan mode Terang yang bekerja penuh pada seluruh CSS dan grafik Plotly.
- **Palet biru dan oranye:** Pasangan biru (`#5BA4F5` gelap / `#1F5FA8` terang) dan oranye (`#F59E42` gelap / `#B04D06` terang) ramah buta warna dan terverifikasi WCAG AA (minimal `5,13:1`).
- **Palet 6 wilayah pulau:** Menggunakan warna kategorikal berbasis Okabe-Ito dengan kontras terverifikasi (`>= 5,13:1` pada kedua tema) agar 6 kelompok pulau terbaca jelas di scatter plot V5 dan V6.
- **Radius terukur:** Radius penuh (`9999px`) hanya dipakai pada dock navigasi bawah (adaptasi dari referensi video); panel, input, dan tabel memakai radius `8px`.
- **Tipografi:** Font sistem sans-serif dipilih untuk keterbacaan angka lintas perangkat dan beroperasi penuh secara offline.
- **Tata letak bervariasi (RHYTHM 2):** Overview menggunakan strip metrik terhierarki dan proporsi grafik 60/40; Analysis memadukan peringkat, dumbbell, dua scatter, dan distribusi; Geographic memberi kanvas dominan 62% untuk peta yang menyatu ke latar.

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


## Desain Antarmuka Editorial Vintage-Modern

Tampilan dashboard menggunakan gaya **Editorial Vintage-Modern** yang mengutamakan hierarki tipografi cetak, palet bone/ink monokrom hangat, dan satu warna aksen terakota untuk angka serta garis fokus data.

### Dials & Palet Tema

- **Mode Default (`Terang`)**: latar `#DEDFD3`, permukaan grafik `#D2D3C6`, tinta `#1E1E1C`, tinta sekunder `#43433E`, teks redup `#52524C`, aksen mark grafik `#C4561A`, aksen teks kecil `#943A0C`, batas `#9E9F94`.
- **Mode Sekunder (`Gelap`)**: latar `#1E1E1C`, permukaan `#282824`, tinta `#DEDFD3`, teks redup `#A4A499`, aksen `#EA7A3C`, batas `#52524C`.
- **Tipografi Luring**: font `Archivo` (bobot 400, 600, 900) dan `Instrument Serif` (bobot 400) disematkan sebagai `.woff2` lokal di `app/assets/fonts/` tanpa ketergantungan jaringan saat runtime.
- **Hero Split-Screen & Navigasi**: hero dua panel `41fr / 59fr` di halaman Overview menampilkan siluet batas 38 provinsi GeoJSON monokrom di kiri, headline lintas panel dengan ikon bintang empat sudut di huruf `O`, tombol kapsul `LIHAT ANALISIS`, inset tren nasional V1, dan tab `JELAJAHI DATA`; header dua kolom menyediakan tautan halaman (`Overview`, `Analysis`, `Geographic`), anchor informasi halaman, tombol `UNDUH DATA` CSV, toggle `ID/EN`, dan toggle `Terang/Gelap`.

### Verifikasi Kontras WCAG AA & Responsivitas

- Seluruh pasangan teks utama dan sekunder pada mode `Terang` maupun `Gelap` telah diverifikasi melampaui ambang `4.5:1`, sedangkan aksen mark besar `#C4561A` pada `#DEDFD3` (`3.32:1`) melampaui ambang non-teks `3:1` dan menggunakan `#943A0C` (`5.44:1` pada `#DEDFD3`, `4.83:1` pada `#D2D3C6`) untuk teks kecil.
- Tata letak telah diverifikasi pada viewport `1440x900`, `1024x768`, dan `390x844` tanpa overflow horizontal maupun error konsol, serta lolos seluruh skenario `python tests/smoke_app.py` dan `python -m src.validate`.

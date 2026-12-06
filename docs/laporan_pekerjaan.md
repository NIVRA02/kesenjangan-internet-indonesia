# Laporan Pekerjaan Dashboard dan Pipeline Data Visualisasi

Proyek: **Visualisasi Kesenjangan Akses Internet serta Hubungannya dengan IPM dan Kemiskinan antar Provinsi di Indonesia (2019-2024)**  
Lokasi kerja: `D:\KULLIAH\Data Visualization\Projek Akhir`  
Tanggal pengerjaan dan verifikasi: 6 Desember 2026

---

## 1. Yang Selesai

Seluruh file berikut dibuat dari awal, terhubung satu sama lain, dan tidak menyentuh folder `dataset\`, `Project_UAS_Data_Visualisasi.pdf`, `Rancangan_Project_UAS_Data_Visualisasi.docx`, maupun video referensi `.mp4`:

- `requirements.txt` (126 B): daftar 9 dependensi Python (`pandas`, `numpy`, `openpyxl`, `scipy`, `plotly`, `streamlit`, `nbformat`, `nbconvert`, `ipykernel`).
- `.streamlit/config.toml`: konfigurasi tema dasar Neo-Brutalis (`base="light"`, latar `#F4F0E6`, aksen `#D55E00`).
- `src/__init__.py` (0 B): penanda paket Python `src`.
- `src/config.py` (11.077 B): jalur file, daftar kanonik 38 provinsi, pemetaan `provinsi_geo` dan `wilayah_pulau`, alias IPM, daftar DOB Papua, konstanta catatan, serta palet warna WCAG AA Gelap dan Terang.
- `src/cleaning.py` (19.081 B): pipeline pembersihan dan penggabungan 3 tabel BPS mentah menjadi tabel long 684 baris, agregat nasional 18 baris, tabel pemetaan nama, audit kualitas, dan workbook Excel 5 sheet.
- `src/analysis.py` (4.190 B): fungsi analitik terpusat untuk ranking, dumbbell kota-desa, komposisi status nasional, filter titik scatter V5/V6, dan korelasi Pearson + garis OLS (`scipy.stats`).
- `src/validate.py` (10.947 B): 5 kelompok uji otomatis yang memverifikasi struktur, jumlah NaN, kolom turunan, nilai pasti nasional dan provinsi spesifik, anomali KEP. RIAU 2022, aturan DOB Papua, serta jumlah titik scatter V5/V6.
- `src/insights.py` (13.631 B): generator otomatis 6 draf insight (5 utama + 1 cadangan) yang seluruh angkanya dihitung langsung dari `dataset_final_long.csv` dan `dataset_nasional.csv`.
- `app/__init__.py`, `app/components/__init__.py`, `app/views/__init__.py` (0 B): penanda paket Python `app`.
- `app/streamlit_app.py` (1.224 B): entrypoint Streamlit 3 halaman memakai `st.navigation(..., position="hidden")`, sidebar filter global, dan injeksi tema Gelap/Terang.
- `app/components/filters.py` (2.337 B): sidebar global berisi toggle tema Gelap/Terang, slider Tahun 2019-2024, radio Tipe daerah, multiselect Wilayah pulau, selectbox Provinsi sorotan, dan tombol Atur ulang filter.
- `app/components/layout.py` (7.272 B): pemuat data ter-cache, injeksi CSS tema via `st.html`, header minimalis terpusat, strip KPI terhierarki, catatan konteks dinamis, dock navigasi kapsul bawah (`st.switch_page`), dan footer sumber/metodologi.
- `app/components/charts.py` (30.472 B): fungsi grafik murni Plotly untuk V1 sampai V8 plus grafik tren detail provinsi (dibagi bersama dashboard dan notebook), termasuk pembalikan orientasi ring GeoJSON CW di memori.
- `app/assets/styles.css` (13.491 B): gaya studio gelap/terang, kontras widget Streamlit, dock kapsul bawah mengambang (`position: fixed`), state fokus keyboard, dan breakpoint responsif `<= 1024px` serta `<= 640px`.
- `app/views/overview.py` (4.500 B): halaman `Overview` berisi 5 KPI terhierarki, grafik V1 (tren nasional 2019-2024), V7 (proporsi provinsi vs rata-rata nasional), dan ringkasan gap kota-desa.
- `app/views/analysis.py` (4.640 B): halaman `Analysis` berisi V2 (bar ranking provinsi), V4 (dumbbell kota-desa), V5 (scatter IPM vs internet), V6 (scatter kemiskinan P0 Maret vs internet), dan V8 (distribusi boxplot 2019-2024).
- `app/views/geographic.py` (9.406 B): halaman `Geographic dan Detail` berisi peta choropleth offline 38 provinsi (V3), selectbox provinsi tersinkronisasi dengan klik peta, panel ringkasan provinsi, grafik tren 2019-2024, tabel tersaring, dan tombol unduh CSV.
- `tests/smoke_app.py` (4.670 B): skrip uji otomatis berbasis `streamlit.testing.v1.AppTest` yang menguji entrypoint, toggle tema, reset filter, selectbox provinsi, perpindahan 3 halaman via dock bawah, serta 27 skenario matriks filter.
- `data_clean/dataset_final_long.csv` (88.469 B): 684 baris x 15 kolom data bersih provinsi.
- `data_clean/dataset_nasional.csv` (828 B): 18 baris x 6 kolom agregat resmi `INDONESIA`.
- `data_clean/dataset_final.xlsx` (61.101 B): workbook Excel 5 sheet (`long`, `nasional`, `pemetaan_nama`, `kamus_data`, `kualitas_data`).
- `data_clean/pemetaan_nama.csv` (1.494 B): 38 baris pemetaan nama provinsi BPS ke GeoJSON dan `wilayah_pulau`.
- `data_clean/kualitas_data.csv` (1.975 B): 19 baris ringkasan audit kualitas data per metrik.
- `notebooks/01_cleaning.ipynb` (70.083 B): notebook pembersihan dan audit kualitas yang memanggil `src/cleaning.py` dan `src/validate.py`, sudah dieksekusi dengan output tersimpan.
- `notebooks/02_eksplorasi.ipynb` (884.273 B): notebook eksplorasi V1 sampai V8 memakai fungsi murni Plotly dari `app/components/charts.py` dan tabel ringkas pertanyaan-grafik-temuan, sudah dieksekusi dengan output tersimpan.
- `docs/README.md` (5.519 B): panduan instalasi, struktur proyek, cara menjalankan ulang pipeline dan dashboard, sumber data, dan keterbatasan.
- `docs/data_dictionary.md` (5.540 B): kamus 15 kolom tabel long, 6 kolom nasional, serta metadata 4 dataset sumber sesuai syarat dosen.
- `docs/data_quality_report.md` (6.339 B): laporan pembersihan per langkah, rincian NaN, asimetri DOB Papua, anomali KEP. RIAU 2022, keputusan penanganan, dan keterbatasan analitik.
- `docs/insights_draft.md` (8.264 B): draf 6 insight (5 utama + 1 cadangan) hasil `src/insights.py` berpola Insight, Evidence, Interpretation, Recommendation.
- `docs/laporan_pekerjaan.md` (dokumen ini): laporan akhir 8 bagian beserta hasil Delivery Gate UI.

---

## 2. Bukti Verifikasi

### 2.1 Hasil Perintah Bagian 10

| Langkah | Perintah | Status | Bukti Keluaran Aktual |
|---|---|---|---|
| 1 | `python -m pip install -r requirements.txt` (di luar sandbox untuk akses jaringan PyPI) | **LOLOS** (kode 0) | Terpasang: `pandas 3.0.3`, `numpy 2.5.0`, `openpyxl 3.1.5`, `scipy 1.18.1`, `plotly 7.2.0`, `streamlit 1.68.0`, `nbformat 5.11.1`, `nbconvert 7.17.2`, `ipykernel 7.4.0`. |
| 2 | `python -m src.cleaning` | **LOLOS** (kode 0) | Mencetak 684 baris x 15 kolom (`dataset_final_long.csv`), 18 baris nasional (`dataset_nasional.csv`), 618 baris lengkap 3 variabel utama, dan menulis seluruh 5 file di `data_clean\`. |
| 3 | `python -m src.validate` | **LOLOS** (kode 0) | 5 kelompok uji lolos: Struktur tabel & GeoJSON, NaN & kolom turunan, Nilai pasti nasional, Nilai pasti provinsi & KEP. RIAU 2022, Aturan DOB Papua & scatter V5/V6. |
| 4 | `python -m src.insights` | **LOLOS** (kode 0) | Menulis `docs/insights_draft.md` (8.264 B, 6 insight lengkap terhitung otomatis dari CSV). |
| 5 | `python -m jupyter nbconvert --to notebook --execute --inplace notebooks/01_cleaning.ipynb` dan `02_eksplorasi.ipynb` | **LOLOS** (kode 0) | `01_cleaning.ipynb` (70.083 B) dan `02_eksplorasi.ipynb` (884.273 B, dieksekusi ulang setelah pembaruan peta CW dan tata letak grafik) selesai tanpa galat sel. |
| 6 | `python -u tests/smoke_app.py` (`streamlit.testing.v1.AppTest`) | **LOLOS** (kode 0) | Entrypoint + toggle tema Gelap/Terang + reset filter + selectbox provinsi + perpindahan 3 halaman via tombol dock bawah lulus tanpa exception dan tanpa peringatan depresiasi; seluruh **27 skenario matriks** (`overview`, `analysis`, `geographic` x 9 kombinasi filter termasuk 2024 Gelap/Terang, 2019, 2022 KEP. RIAU, 2023 Perdesaan DKI, 2024 Perkotaan, 2022 Perdesaan, Maluku-Papua, dan state kosong) lulus 100%. |
| 7 | Probe server hidup (`python -m streamlit run app/streamlit_app.py --server.headless true --server.port 8501` + cek `/_stcore/health`) | **LOLOS** (kode 0) | Mengembalikan `Health HTTP 200: ok` lalu proses server dihentikan bersih. |
| 8 | Audit em dash (`chr(0x2014)`) di seluruh `*.py`, `*.md`, `*.ipynb`, `*.csv`, `*.css`, `*.toml` hasil kerja | **LOLOS** (kode 0) | 0 kemunculan `U+2014` di seluruh file hasil kerja (dicek ulang setelah penulisan dokumen ini). |
| 9 | Inventaris ukuran, baris, dan pengecekan file terlindungi | **LOLOS** (kode 0) | Seluruh file keluaran terverifikasi (lihat Bagian 1); `dataset\` (3 file utuh), `.pdf`, `.docx`, dan `.mp4` tidak berubah. |

### 2.2 Uji Interaktif Browser Langsung (Playwright Chromium, Desktop 1280x800 & Mobile 390x844)

Uji langsung dijalankan terhadap server Streamlit hidup pada port 8502 dengan tangkapan layar pada tiap kondisi, termasuk saat kursor mengarah (hover) ke grafik:

- **Overview (Gelap dan Terang, 1280x800):** `H1 = "Kondisi dan Tren Pemerataan Akses Internet Indonesia"`, `overflow = False`, grafik V1 dan V7 menempatkan legenda rapi di bawah sumbu X tanpa tumpang tindih dengan judul atau toolbar hover; tombol `Atur ulang filter` bergaya kontras gelap (`rgb(243,244,246)` pada `rgb(20,22,29)`).
- **Toggle Tema Terang -> Gelap:** Mode Terang mengubah kanvas `stApp` ke `rgb(248, 250, 252)` dan selectbox ke `bg=rgb(248, 250, 252)` dengan teks `rgb(17, 24, 39)` (rasio kontras `17,74:1`); kembali ke Gelap mengubah kanvas ke `rgb(10, 11, 14)`.
- **Reset Filter:** Tombol `Atur ulang filter` diklik tanpa galat.
- **Dock -> Analysis (1280x800):** `H1 = "Peringkat Provinsi, Kesenjangan Kota-Desa, dan Korelasi Sosial Ekonomi"`, `5` grafik Plotly tergambar (V2, V4, V5, V6, V8). Diverifikasi lewat tangkapan layar hover: toolbar Plotly berada di zona `44px` di atas judul tanpa menimpa teks judul; seluruh nama provinsi (`PAPUA PEGUNUNGAN`, `NUSA TENGGARA TIMUR`, `KEP. BANGKA BELITUNG`) dan nilai persentase (`89.26%`, `87.84%`, `84.44%`) utuh berkat `automargin=True`; legenda scatter V5 dan V6 berada rapi di bawah plot sehingga tidak menimpa subjudul korelasi; dock kapsul terpusat di akhir konten (`height = [44, 44, 44] px`) tanpa menutupi batang grafik.
- **Dock -> Geographic dan Detail (Gelap dan Terang):** `H1 = "Sebaran Geografis Akses Internet 38 Provinsi"`, `2` grafik Plotly tergambar, **`77` path poligon choropleth** tergambar penuh di mode Gelap dan `77` path di mode Terang dengan gradasi merah (rendah), kuning (menengah), dan hijau (tinggi), dropdown `Pilih provinsi untuk panel detail` berada di kolom detail kanan serta tersinkronisasi dengan `Provinsi sorotan` di sidebar, grafik tren detail provinsi menempatkan legenda 2 baris rapi di atas catatan sumber tanpa tabrakan, dan tombol `Unduh tabel tersaring (CSV)` tersedia (`1`).
- **Expander:** `Sumber data dan atribusi` dibuka lewat klik tanpa galat.
- **Mobile 390x844:** `overflow = False`, dock kapsul bawah tetap satu baris rapi di bawah konten dengan tinggi tombol `[44, 44, 44] px`.
- **Galat Browser:** `console_errors = 0`, `page_errors = 0`.

### 2.3 Laporan Delivery Gate UI (`antislop`)

- **Block 1 (Hard Gate: Kejujuran, Kontras, Responsif, Interaksi, Kebersihan): PASS**
  - Kanvas studio gelap `#0B0F1A`/`#131B2E` dan mode Terang `#F4F7FB`/`#FFFFFF` bekerja penuh; palet berwarna diselaraskan langsung dengan encoding data (Biru/Sian nasional & perkotaan, Hijau tertinggi/di atas rata-rata, Merah-Oranye terendah/perdesaan/di bawah rata-rata, Emas pembanding/gap; peta choropleth gradasi Merah-Kuning-Hijau); bebas teks atau tombol gradien biru-sian, bebas garis kiri dekoratif, bebas glow neon, bebas glassmorphism; radius penuh (`9999px`) khusus pada dock navigasi bawah, sedangkan kartu, input, dan tabel memakai `8px`.
- **Block 2 (Purpose-Gate & Keterbacaan WCAG AA): PASS**
  - Seluruh pasangan warna teks utama, teks sekunder, kartu KPI, tombol dock aktif (`#FFFFFF` pada `#1D4ED8` = `6,70:1`), dan chip multiselect (`#FFFFFF` pada `#1D4ED8` = `6,70:1`) diverifikasi WCAG AA pada Gelap (`>= 6,20:1`) dan Terang (`>= 4,58:1`), serta batas komponen non-teks (`>= 3,61:1`).
  - Seluruh kontrol memiliki `cursor: pointer`, state `:disabled` `not-allowed`, `:focus-visible` `2px solid var(--accent)`, dan `@media (prefers-reduced-motion: reduce)`.
- **Block 3 (Liveliness, Tata Letak Responsif, Target Sentuh): PASS**
  - `overflow = False` di `1280px` dan `390px`; tombol dock navigasi bawah tetap 1 baris dengan tinggi `[44, 44, 44] px`; grid KPI bertransisi 5 kolom (`> 1024px`) -> 2 kolom (`<= 1024px`) -> 1 kolom (`<= 640px`).
- **Block 4 (Fungsionalitas Nyata, State Kosong/Galat/Muat, Kualitas Teks): PASS**
  - Seluruh 3 halaman, 6 kontrol filter global, sinkronisasi `Provinsi sorotan` <-> `Pilih provinsi untuk panel detail`, toggle Gelap/Terang, reset filter, unduh CSV, dan 2 expander teruji hidup (`27/27` skenario AppTest + Playwright `console_errors = 0`, `page_errors = 0`).
  - State kosong (wilayah kosong / DKI Perdesaan), state galat (`get_data_or_stop`), dan indikator muat (`st.spinner`) aktif dan teruji; antarmuka bahasa Indonesia bebas em dash (`0`).

---

## 3. Angka Hasil Data

### 3.1 Dimensi dan Kelengkapan
- `dataset_final_long.csv`: **684 baris** x **15 kolom** (6 tahun x 38 provinsi x 3 tipe daerah).
- `dataset_nasional.csv`: **18 baris** x **6 kolom** (6 tahun x 3 tipe daerah, agregat resmi `INDONESIA`).
- Baris dengan ketiga variabel utama (`persen_internet`, `ipm`, `persen_miskin`) terisi sekaligus: **618 baris** (90,35%).
- Baris dengan `flag_anomali_internet = True`: tepat **3 baris** (`KEP. RIAU` tahun 2022 untuk `Perkotaan`, `Perdesaan`, dan `Perkotaan+Perdesaan`).

### 3.2 Jumlah NaN per Kolom (`dataset_final_long.csv`)
| Kolom | Jumlah NaN | Penjelasan |
|---|---|---|
| `persen_internet` | 66 | 60 baris 4 DOB Papua (2019-2023 x 3 tipe) + 6 baris DKI Jakarta Perdesaan (2019-2024) |
| `persen_miskin` | 66 | Sama persis dengan pola kekosongan `persen_internet` |
| `selisih_dari_nasional` | 66 | Mengikuti `persen_internet` |
| `status_vs_nasional` | 66 | Mengikuti `persen_internet` |
| `gap_kota_desa` | 78 | 60 baris 4 DOB Papua (2019-2023) + 18 baris DKI Jakarta (seluruh tahun x 3 tipe karena tanpa perdesaan) |
| `ipm` | 36 | 4 DOB Papua pada 2019-2021 x 3 tipe daerah (terisi mulai 2022) |
| `kategori_ipm` | 36 | Mengikuti `ipm` |
| Kolom lainnya (`tahun`, `provinsi`, `provinsi_geo`, `wilayah_pulau`, `tipe_daerah`, `persen_internet_nasional`, `flag_anomali_internet`, `catatan_data`) | 0 | Lengkap pada seluruh 684 baris |

### 3.3 Jumlah Provinsi Bernilai dan Titik Scatter per Tahun (Tipe `Perkotaan+Perdesaan`)
| Tahun | Provinsi Internet | Provinsi IPM | Provinsi Kemiskinan | Titik Scatter V5 (IPM vs Internet) | Titik Scatter V6 (Kemiskinan vs Internet) |
|---|---|---|---|---|---|
| 2019 | 34 | 34 | 34 | 34 | 34 |
| 2020 | 34 | 34 | 34 | 34 | 34 |
| 2021 | 34 | 34 | 34 | 34 | 34 |
| 2022 | 34 | 38 | 34 | **32** (PAPUA & PAPUA BARAT dikecualikan) | 34 |
| 2023 | 34 | 38 | 34 | **32** (PAPUA & PAPUA BARAT dikecualikan) | 34 |
| 2024 | 38 | 38 | 38 | 38 | 38 |

---

## 4. Selisih terhadap Dokumen Prompt

1. **Jumlah baris non-provinsi di sheet IPM (`Data 1`):** File mentah memiliki **583 baris** total (4 baris header/catatan + 38 provinsi + 1 `INDONESIA` + **540 baris non-provinsi**), berbeda dari estimasi ~514 kabupaten/kota di prompt. Penyebabnya adalah 26 kabupaten/kota wilayah pemekaran Papua muncul ganda di bawah provinsi induk dan DOB di tabel BPS. Filter case-sensitive berbasis daftar kanonik 38 provinsi tetap mengekstrak tepat 38 provinsi tanpa salah mengambil baris kabupaten `Gorontalo`.
2. **Orientasi ring GeoJSON (`indonesia-38-provinces.geojson`):** Seluruh **207 ring luar** pada file GeoJSON mentah berorientasi berlawanan arah jarum jam (CCW, sesuai standar RFC 7946). Mesin `d3-geo` pada `plotly.graph_objects.Choropleth` menganggap ring CCW sebagai komplemen bola bumi sehingga awalnya menghasilkan 0 path poligon tergambar. Diatasi dengan fungsi `_rewind_geojson_cw` di memori (`app/components/charts.py`) tanpa mengubah file mentah di `dataset\`.
3. **API Streamlit `1.68.0`:** Parameter `use_container_width=True` telah didepresiasi pada Streamlit `1.68.0`, sehingga seluruh pemanggilan grafik, tabel, dan tombol memakai `width="stretch"` agar berjalan bersih tanpa peringatan.
4. **Nilai pasti data (Bagian 8 prompt):** Tidak ada satu pun selisih angka data terhadap tabel uji nilai pasti pada Bagian 8 prompt; seluruh angka nasional, provinsi spesifik, anomali KEP. RIAU 2022, dan jumlah titik scatter cocok persis.

---

## 5. Keputusan Teknis dan Alasannya

1. **Navigasi 3 halaman lewat dock kapsul terpusat (`st.navigation(..., position="hidden")` + `st.switch_page`):** Menyembunyikan daftar halaman bawaan sidebar agar navigasi utama mengikuti estetika dock kapsul bawah dari referensi video pengguna. Dock ditempatkan dalam aliran dokumen terpusat (`position: relative`, sebelum footer expander) alih-alih `position: fixed` agar tidak pernah menutupi batang grafik, nama provinsi, atau tabel saat pengguna menggulir halaman.
2. **Ruang khusus toolbar hover (`44px`) dan legenda bawah pada grafik Plotly:** Seluruh grafik menyisakan `44px` di tepi atas untuk toolbar hover Plotly/Streamlit (`config=PLOTLY_CONFIG`), legenda multi-item (V1, V5, V6, V7, tren detail provinsi) ditempatkan di bawah sumbu X agar bebas tabrakan dengan subjudul, dan V2/V4 mengaktifkan `automargin=True` serta `cliponaxis=False` agar label provinsi dan angka persentase tidak terpotong di lebar layar laptop `1280px`.
3. **Kombinasi `.streamlit/config.toml` + `st.html("<style>...</style>")`:** Menetapkan tema gelap baku agar widget bawaan Streamlit (slider, radio, multiselect) selaras secara alami dengan `#0A0B0E` dan aksen biru `#5BA4F5`. Penggunaan `st.html` alih-alih `st.markdown` mencegah parser Markdown mengubah selektor CSS `>` menjadi `&gt;`, sehingga toggle mode Terang dapat menimpa warna selectbox, multiselect, tombol, dan dock dengan kontras penuh.
4. **`theme=None` pada seluruh `st.plotly_chart`:** Memastikan tema bawaan Streamlit tidak menimpa palet kontras WCAG AA, latar belakang, atau warna garis yang disusun khusus di `app/components/charts.py`.
5. **Sinkronisasi kontrol provinsi (`_map_clicked_prov` & `_pending_sorotan`):** Pada Streamlit, mengubah state widget setelah dirender memicu `StreamlitAPIException`. Pemilihan via klik peta dan `Pilih provinsi untuk panel detail` disinkronkan melalui staging key sebelum widget dirender, sementara `Provinsi sorotan` di sidebar otomatis memperbarui `provinsi_terpilih` untuk panel detail.
6. **Pembalikan ring GeoJSON CW ter-cache di memori + proyeksi Mercator penuh:** Mempertahankan file mentah `dataset/indonesia-38-provinces.geojson` 100% utuh, sekaligus memastikan peta 38 provinsi Indonesia tampil besar memenuhi lebar kolom dengan colorbar horizontal di bawah peta (di dashboard maupun di `notebooks/02_eksplorasi.ipynb`).
7. **Skala warna peta choropleth Merah-Kuning-Hijau:** Atas permintaan pemilik project, peta choropleth memakai gradasi merah (`0%`), kuning (`50%`), dan hijau (`100%`) pada mode Gelap maupun Terang (terpisah dari pasangan biru-oranye di grafik analisis).
8. **Eksekusi perintah jaringan/loopback di luar sandbox Windows:** Pada Windows, sandbox memblokir jaringan PyPI dan `socket.accept()` loopback internal `asyncio`/`zmq` (`WinError 10013`). Oleh karena itu hanya perintah yang membutuhkannya (`pip install`, `nbconvert --execute`, `smoke_app.py`, probe server, dan Playwright) yang dijalankan di luar sandbox, sedangkan `src.cleaning`, `src.validate`, `src.insights`, dan audit file berjalan penuh di dalam sandbox.

---

## 6. Masalah Terbuka dan Keterbatasan

1. **Simulasi klik koordinat poligon peta:** Diuji otomatis melalui `st.selectbox("Pilih provinsi untuk panel detail")`, verifikasi 77 path SVG tergambar, dan inspeksi alur handler `on_select`, tetapi klik mouse langsung pada koordinat poligon kanvas peta belum disimulasikan otomatis dalam skrip Playwright. Disarankan mencoba satu klik langsung pada poligon provinsi di browser saat demo presentasi.
2. **Keterbatasan data DOB Papua (2019-2023):** 4 DOB Papua belum memiliki data Internet dan Kemiskinan sebelum 2024; angka `PAPUA` dan `PAPUA BARAT` pada 2024 tidak dapat dibandingkan langsung sebagai pertumbuhan organik terhadap 2023 karena perubahan batas administratif.
3. **Anomali sumber BPS `KEP. RIAU` 2022:** Nilai Perkotaan `85,00%`, Perdesaan `94,95%`, dan Total `82,40%` mustahil secara matematis namun dipertahankan apa adanya dengan tanda bintang (`*`), `flag_anomali_internet = True`, dan catatan eksplisit di grafik serta laporan.
4. **Periode Kemiskinan (P0):** Seluruh seri 2019-2024 memakai Semester 1 (Maret) karena data September 2023 kosong di sumber BPS.
5. **Batas interpretasi analitik:** Korelasi Pearson tidak membuktikan hubungan sebab akibat; proporsi jumlah provinsi di bawah rata-rata bukan proporsi jumlah penduduk; luas daratan pada peta choropleth tidak mencerminkan bobot penduduk (DKI Jakarta dan Jawa tampak kecil secara spasial dibanding Papua atau Kalimantan).
6. **Label dock pada layar 390px:** Agar dock bawah tetap satu baris dengan target sentuh 44px dan 0px horizontal overflow di ponsel `390px`, tombol ketiga dipangkas dengan elipsis (`Geographic da...`).

---

## 7. Langkah Menjalankan Dashboard dan Lokasi File Keluaran

Dari PowerShell di folder proyek `D:\KULLIAH\Data Visualization\Projek Akhir`:

```powershell
# 1. Instal dependensi (sekali saja bila belum terpasang)
python -m pip install -r requirements.txt

# 2. (Opsional) Bangun ulang dataset bersih, validasi, dan draf insight
python -m src.cleaning; python -m src.validate; python -m src.insights

# 3. Jalankan dashboard interaktif
python -m streamlit run app/streamlit_app.py
```

Lokasi file keluaran utama:
- Dataset bersih (CSV & Excel 5 sheet): `data_clean\` (`dataset_final_long.csv`, `dataset_nasional.csv`, `dataset_final.xlsx`, `pemetaan_nama.csv`, `kualitas_data.csv`).
- Kode pipeline dan analitik: `src\`.
- Aplikasi dashboard Streamlit 3 halaman: `app\streamlit_app.py`.
- Pengujian otomatis dashboard: `tests\smoke_app.py`.
- Notebook teruji dengan output tersimpan: `notebooks\01_cleaning.ipynb` dan `notebooks\02_eksplorasi.ipynb`.
- Dokumentasi dan laporan proyek: `docs\README.md`, `docs\data_dictionary.md`, `docs\data_quality_report.md`, `docs\insights_draft.md`, `docs\laporan_pekerjaan.md`.

---

## 8. Hal yang Perlu Diperbarui di `Rancangan_Project_UAS_Data_Visualisasi.docx`

Dokumen `.docx` tidak diubah sesuai batasan ruang lingkup. Berikut butir yang disarankan untuk diselaraskan secara manual sebelum pengumpulan akhir:

1. **Kunci join peta diganti dari `kode_prov` ke `provinsi_geo`:** Pada file GeoJSON 38 provinsi, `KODE_PROV` tidak unik (`91` dipakai 4 provinsi Papua, `92` dipakai 2 provinsi Papua Barat) dan `feature.id` kosong. Join peta wajib menggunakan `featureidkey="properties.PROVINSI"` dengan kolom `provinsi_geo` (dan pembalikan orientasi ring CW di memori untuk Plotly).
2. **Skema tabel final menjadi 15 kolom (bukan 13 kolom rancangan awal):** Penambahan 2 kolom audit kualitas yaitu `flag_anomali_internet` (boolean) dan `catatan_data` (teks) untuk menandai anomali KEP. RIAU 2022, DOB Papua, dan DKI Jakarta tanpa perdesaan.
3. **Dokumentasi asimetri DOB Papua dan aturan scatter V5:** Tambahkan catatan bahwa IPM DOB Papua terisi sejak 2022 sedangkan Internet dan Kemiskinan mulai 2024, sehingga scatter V5 (IPM vs Internet) tahun 2022 dan 2023 mengecualikan `PAPUA` dan `PAPUA BARAT` (`n = 32`) agar cakupan wilayah sebanding.
4. **Dokumentasi anomali sumber BPS `KEP. RIAU` 2022:** Cantumkan secara transparan pada subbab kualitas data bahwa nilai 2022 (`85,00%` Kota, `94,95%` Desa, `82,40%` Total) dipertahankan apa adanya dengan penandaan eksplisit.
5. **Angka final hasil eksekusi:** Perbarui ringkasan dataset menjadi 684 baris x 15 kolom (618 baris lengkap 3 variabel utama), tabel agregat nasional terpisah 18 baris x 6 kolom, serta angka korelasi 2024 aktual (`r = 0,912` untuk IPM vs Internet, `r = -0,877` untuk Kemiskinan P0 Maret vs Internet).
6. **Arah antarmuka dashboard:** Perbarui deskripsi desain UI untuk mencerminkan tema **Neo-Brutalisme** (`#F4F0E6` Terang / `#141413` Gelap), topbar navigasi 1 baris, hero 2 kolom dengan grafik tren 0-100%, grid Regional Pulse & Top/Bottom 5, tab *progressive disclosure*, gradien perseptual kontinu 7-stop, dan encoding Okabe-Ito.

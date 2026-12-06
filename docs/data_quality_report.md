# Laporan Kualitas Data (Data Quality Report)

Dokumen ini merangkum hasil audit, pembersihan, nilai kosong, anomali sumber, dan batasan metodologis dari eksekusi `python -m src.cleaning` dan `python -m src.validate` pada 6 Desember 2026.

## 1. Ringkasan Langkah Pembersihan (`data_clean/kualitas_data.csv`)

| Tahap | Baris Masuk | Baris Keluar | Keterangan |
|---|---:|---:|---|
| 1. Deteksi file sumber XLSX | 2 | 2 | Deteksi berdasarkan isi sheet (`Mengakses Internet`, `Indeks Pembangunan Manusia`, `Persentase Penduduk Miskin`) |
| 2. Parse Internet (long) | 39 | 684 | 38 provinsi x 6 tahun x 3 tipe; 18 baris `INDONESIA` dipisah ke `dataset_nasional.csv` |
| 3. Parse Kemiskinan P0 Maret (long) | 39 | 684 | Seluruh kolom terverifikasi `Semester 1 (Maret)`; grup `Jumlah` disamakan menjadi `Perkotaan+Perdesaan`; 18 baris `INDONESIA` dipisah |
| 4. Parse IPM (filter case-sensitive) | 579 | 228 | 38 provinsi x 6 tahun; baris kabupaten/kota dibuang (mencegah bentrokan `Gorontalo` kab vs `GORONTALO` prov); alias `KEPULAUAN RIAU` -> `KEP. RIAU` dan `D I YOGYAKARTA` -> `DI YOGYAKARTA`; 6 baris `INDONESIA` dipisah |
| 5-7. Kerangka lengkap dan left merge | 684 | 684 | 0 duplikat kunci (`tahun`, `provinsi`, `tipe_daerah`) |
| 8-12. Kolom pemetaan, turunan, dan flag | 684 | 684 | 15 kolom final; 38 dari 38 `provinsi_geo` cocok persis dengan GeoJSON |
| 13. Validasi otomatis `src/validate.py` | 5 uji | 5 lolos | Seluruh uji struktur, NaN, nilai pasti, dan jumlah titik scatter lolos |

---

## 2. Ringkasan Nilai Kosong (NaN)

Total baris dataset final: **684 baris**. Jumlah baris dengan ketiga variabel utama (`persen_internet`, `persen_miskin`, `ipm`) terisi bersama: **618 baris**.

| Kolom | Jumlah NaN | Persentase | Penyebab |
|---|---:|---:|---|
| `persen_internet` | 66 | 9,65% | `DKI JAKARTA` Perdesaan (6 baris) + 4 DOB Papua 2019-2023 (60 baris) |
| `persen_miskin` | 66 | 9,65% | `DKI JAKARTA` Perdesaan (6 baris) + 4 DOB Papua 2019-2023 (60 baris) |
| `status_vs_nasional` | 66 | 9,65% | Mengikuti `persen_internet` |
| `selisih_dari_nasional` | 66 | 9,65% | Mengikuti `persen_internet` |
| `gap_kota_desa` | 78 | 11,40% | `DKI JAKARTA` seluruh tipe (18 baris) + 4 DOB Papua 2019-2023 (60 baris) |
| `ipm` | 36 | 5,26% | 4 DOB Papua 2019-2021 x 3 tipe (36 baris) |
| `kategori_ipm` | 36 | 5,26% | Mengikuti `ipm` |

Seluruh tanda `-` pada file BPS dikonversi menjadi `NaN` (kosong di CSV). Tidak ada nilai kosong yang diisi nol atau diimputasi.

---

## 3. Cakupan Provinsi per Tahun (Tipe `Perkotaan+Perdesaan`)

| Tahun | Internet (n) | Scatter V5: IPM vs Internet (n) | Scatter V6: Kemiskinan vs Internet (n) | Catatan |
|---|---:|---:|---:|---|
| 2019 | 34 | 34 | 34 | 4 DOB Papua belum ada di ketiga tabel |
| 2020 | 34 | 34 | 34 | 4 DOB Papua belum ada di ketiga tabel |
| 2021 | 34 | 34 | 34 | 4 DOB Papua belum ada di ketiga tabel |
| 2022 | 34 | **32** | 34 | `PAPUA` dan `PAPUA BARAT` dikecualikan pada V5 karena beda tahun DOB |
| 2023 | 34 | **32** | 34 | `PAPUA` dan `PAPUA BARAT` dikecualikan pada V5 karena beda tahun DOB |
| 2024 | 38 | 38 | 38 | Ketiga tabel lengkap 38 provinsi (default tampilan dashboard) |

---

## 4. Temuan Khusus dan Keputusan Penanganan

### 4.1 Asimetri Tahun Pemekaran 4 DOB Papua
- Pada dataset **IPM (`NDk0IzI=`)**, 4 provinsi DOB Papua (`PAPUA BARAT DAYA`, `PAPUA SELATAN`, `PAPUA TENGAH`, `PAPUA PEGUNUNGAN`) sudah terisi mulai **2022 sampai 2024** (`-` hanya di 2019 sampai 2021), menyebabkan IPM provinsi induk `PAPUA` melonjak dari `60,62` (2021) menjadi `71,76` (2022).
- Pada dataset **Akses Internet (`NjU2IzI=`)** dan **Kemiskinan P0 (`MTkyIzI=`)**, 4 DOB Papua baru terisi pada **2024** (`-` di 2019 sampai 2023), menyebabkan pada 2024 akses internet total `PAPUA` melonjak dari `29,87%` (2023) menjadi `62,24%` (2024) dan kemiskinan total `PAPUA` turun dari `26,03%` (2023) menjadi `17,26%` (2024).
- **Keputusan penanganan:**
  1. Tampilan default dashboard diarahkan ke tahun **2024** (38 provinsi lengkap di ketiga tabel).
  2. Khusus grafik **V5 (Scatter IPM vs Internet)** pada 2022 dan 2023, `PAPUA` dan `PAPUA BARAT` dikecualikan (`n = 32`) dengan keterangan eksplisit di bawah grafik.
  3. Tren nasional memakai baris agregat resmi `INDONESIA` yang konsisten di semua tahun.
  4. Lonjakan `PAPUA` pada 2024 diberi catatan sebagai efek pemekaran wilayah, bukan kemajuan infrastruktur murni.

### 4.2 Anomali Sumber BPS: `KEP. RIAU` Tahun 2022 (Internet)
- Pada file resmi BPS tahun 2022, `KEP. RIAU` mencatat `Perkotaan = 85,00%`, `Perdesaan = 94,95%`, dan `Perkotaan+Perdesaan = 82,40%`.
- Secara matematis, rata-rata gabungan tidak mungkin lebih rendah daripada kedua komponennya (sebagai pembanding, Perdesaan `KEP. RIAU` sebesar `52,35%` pada 2021 dan `63,07%` pada 2023). Indikasi kuat terjadi kesalahan entri pada sumber publikasi BPS.
- **Keputusan penanganan:** Nilai asli BPS dipertahankan tanpa diubah diam-diam, ditandai `flag_anomali_internet = True` pada 3 baris terkait, diberi penanda visual (`*` / marker berlian), dan disertai catatan kaki pada grafik yang menampilkannya.

### 4.3 Periode Kemiskinan (P0)
- Seluruh data kemiskinan mengambil periode **`Semester 1 (Maret)`** karena pada tabel resmi BPS tahun 2023 kolom `Semester 2 (September)` dan `Tahunan` bernilai `-`.

### 4.4 Outlier Ekstrem
- `PAPUA PEGUNUNGAN` pada 2024 mencatat akses internet total `6,76%` (`Perdesaan 4,15%`) dan kemiskinan `32,97%`. Nilai ini merupakan kondisi nyata wilayah pedalaman, sehingga dipertahankan (tidak dibuang) dan dijelaskan pada boxplot V8.

---

## 5. Daftar Keterbatasan Analisis
1. **Korelasi bukan sebab akibat:** Garis tren OLS dan nilai `r` Pearson pada V5 dan V6 menunjukkan asosiasi statistik antarprovinsi, bukan bukti hubungan kausal langsung.
2. **Proporsi provinsi bukan proporsi penduduk:** Grafik V7 menghitung proporsi jumlah provinsi di atas dan di bawah rata-rata nasional tanpa pembobotan jumlah penduduk tiap provinsi.
3. **Luas wilayah di peta:** Pada choropleth V3, provinsi berwilayah daratan luas (seperti Papua dan Kalimantan) tampak mendominasi area visual meskipun jumlah penduduknya jauh lebih kecil dibandingkan provinsi di Jawa. Peta selalu didampingi grafik peringkat V2.
4. **Ketidaklengkapan seri DOB Papua sebelum 2024:** Evaluasi pertumbuhan tahunan 4 DOB Papua baru dapat dimulai dari basis tahun 2024.

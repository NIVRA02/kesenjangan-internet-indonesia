# Dokumentasi Dataset dan Kamus Data (Data Dictionary)

## 1. Dokumentasi Dataset Final

| Atribut | Keterangan |
|---|---|
| Nama dataset | Dataset Kesenjangan Akses Internet, IPM, dan Kemiskinan antar Provinsi di Indonesia (2019-2024) |
| Sumber data | 3 tabel resmi Badan Pusat Statistik (BPS) dan 1 file batas wilayah GeoJSON 38 provinsi (`denyherianto`, CC BY 4.0) |
| Tautan sumber 1 (Internet) | https://www.bps.go.id/id/statistics-table/2/NjU2IzI=/persentase-penduduk-berumur-5-tahun-ke-atas-yang-mengakses-internet-selama-tiga-bulan-terakhir--menurut-provinsi-dan-tipe-daerah-.html |
| Tautan sumber 2 (IPM) | https://www.bps.go.id/id/statistics-table/2/NDk0IzI=/-metode-baru--indeks-pembangunan-manusia-menurut-provinsi.html |
| Tautan sumber 3 (Kemiskinan) | https://www.bps.go.id/id/statistics-table/2/MTkyIzI=/persentase-penduduk-miskin--p0--menurut-provinsi-dan-daerah.html |
| Tautan sumber 4 (GeoJSON) | https://github.com/denyherianto/indonesia-geojson-topojson-maps-with-38-provinces |
| Tanggal pengambilan | 6 Desember 2026 (file BPS); 5 Desember 2026 (file GeoJSON) |
| Rentang waktu | 2019 sampai 2024 (6 tahun) |
| Jumlah baris (`dataset_final_long.csv`) | 684 baris (38 provinsi x 6 tahun x 3 tipe daerah) |
| Jumlah baris (`dataset_nasional.csv`) | 18 baris (baris INDONESIA x 6 tahun x 3 tipe daerah) |
| Jumlah variabel (`dataset_final_long.csv`) | 15 variabel (13 variabel inti + 2 variabel flag/catatan) |
| Jumlah variabel (`dataset_nasional.csv`) | 6 variabel |
| Format keluaran | `dataset_final_long.csv`, `dataset_nasional.csv`, `dataset_final.xlsx` (5 sheet) |
| Privasi dan data sensitif | Tidak ada data individu atau pribadi. Seluruh angka merupakan agregat tingkat provinsi. |

---

## 2. Kamus Data: `data_clean/dataset_final_long.csv` (684 baris, 15 kolom)

| No | Nama Kolom | Tipe | Asal | Deskripsi | Aturan NaN |
|---|---|---|---|---|---|
| 1 | `tahun` | `int` | BPS | Tahun pencatatan (2019 sampai 2024) | Tidak boleh kosong (0 NaN) |
| 2 | `provinsi` | `str` | BPS | Nama provinsi kanonik huruf kapital sesuai BPS (kunci bersama `tahun` dan `tipe_daerah`) | Tidak boleh kosong (0 NaN) |
| 3 | `provinsi_geo` | `str` | GeoJSON | Nama provinsi Title Case sesuai `properties.PROVINSI` untuk join peta (`KODE_PROV` tidak unik pada Papua) | Tidak boleh kosong (0 NaN) |
| 4 | `wilayah_pulau` | `str` | Turunan | 6 kelompok pulau: Sumatera (10), Jawa (6), Bali-Nusa Tenggara (3), Kalimantan (5), Sulawesi (6), Maluku-Papua (8) | Tidak boleh kosong (0 NaN) |
| 5 | `tipe_daerah` | `str` | BPS | `Perkotaan`, `Perdesaan`, atau `Perkotaan+Perdesaan` (grup `Jumlah` Kemiskinan disamakan ke `Perkotaan+Perdesaan`) | Tidak boleh kosong (0 NaN) |
| 6 | `persen_internet` | `float` | BPS | Persentase penduduk usia 5+ tahun yang mengakses internet dalam 3 bulan terakhir (satuan persen) | 66 NaN (DKI Perdesaan 6 + 4 DOB Papua 2019-2023 sebanyak 60) |
| 7 | `persen_internet_nasional` | `float` | BPS | Nilai baris `INDONESIA` pada `tahun` dan `tipe_daerah` yang sama (satuan persen) | Tidak boleh kosong (0 NaN) |
| 8 | `selisih_dari_nasional` | `float` | Turunan | `persen_internet - persen_internet_nasional` (satuan poin persentase) | 66 NaN (mengikuti `persen_internet`) |
| 9 | `status_vs_nasional` | `str` | Turunan | `Di atas rata-rata` bila selisih > 0, `Di bawah rata-rata` bila selisih <= 0 | 66 NaN (mengikuti `selisih_dari_nasional`) |
| 10 | `gap_kota_desa` | `float` | Turunan | `Perkotaan - Perdesaan` pada provinsi dan tahun yang sama (poin persentase); nilai diulang di ketiga tipe daerah | 78 NaN (DKI Jakarta 18 + 4 DOB Papua 2019-2023 sebanyak 60) |
| 11 | `ipm` | `float` | BPS | Indeks Pembangunan Manusia `[Metode Baru]` seri SP2010 tingkat provinsi (nilai diulang di ketiga tipe daerah) | 36 NaN (4 DOB Papua 2019-2021 x 3 tipe daerah) |
| 12 | `kategori_ipm` | `str` | Turunan | Klasifikasi BPS: `Sangat tinggi` (>= 80), `Tinggi` (70 sampai < 80), `Sedang` (60 sampai < 70), `Rendah` (< 60) | 36 NaN (mengikuti `ipm`) |
| 13 | `persen_miskin` | `float` | BPS | Persentase penduduk miskin (P0) Semester 1 Maret menurut provinsi dan tipe daerah (satuan persen) | 66 NaN (DKI Perdesaan 6 + 4 DOB Papua 2019-2023 sebanyak 60) |
| 14 | `flag_anomali_internet` | `bool` | Turunan | `True` hanya untuk `KEP. RIAU` tahun 2022 (3 baris) akibat ketidakkonsistenan matematis pada sumber BPS | Tidak boleh kosong (0 NaN) |
| 15 | `catatan_data` | `str` | Turunan | Keterangan ringkas konteks data (DOB Papua, DKI Jakarta, KEP. RIAU 2022, atau Papua induk pasca-pemekaran) | String kosong jika tidak ada catatan |

---

## 3. Kamus Data: `data_clean/dataset_nasional.csv` (18 baris, 6 kolom)

| No | Nama Kolom | Tipe | Deskripsi |
|---|---|---|---|
| 1 | `tahun` | `int` | Tahun pencatatan (2019 sampai 2024) |
| 2 | `tipe_daerah` | `str` | `Perkotaan`, `Perdesaan`, atau `Perkotaan+Perdesaan` |
| 3 | `persen_internet` | `float` | Persentase akses internet baris agregat `INDONESIA` (persen) |
| 4 | `persen_miskin` | `float` | Persentase penduduk miskin P0 Maret baris `INDONESIA` (persen) |
| 5 | `ipm` | `float` | Nilai IPM nasional `INDONESIA` (diulang pada ketiga tipe daerah) |
| 6 | `gap_kota_desa` | `float` | Selisih Perkotaan dikurangi Perdesaan akses internet nasional (poin persentase) |

Catatan perubahan terhadap rancangan awal: kolom `kode_prov` diganti menjadi `provinsi_geo` karena audit file GeoJSON menemukan `KODE_PROV` duplikat pada wilayah pemekaran Papua (`91` dipakai 4 provinsi, `92` dipakai 2 provinsi), sedangkan `properties.PROVINSI` unik di seluruh 38 provinsi.

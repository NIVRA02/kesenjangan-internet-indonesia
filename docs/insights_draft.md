# Draf Data Storytelling (Insight dan Rekomendasi)

> **Draf. Angka dihitung otomatis dari `dataset_final_long.csv`. Verifikasi sebelum masuk laporan.**  
> Sumber data: BPS (Susenas, IPM Metode Baru SP2010, dan Kemiskinan P0 Semester 1 Maret), diakses 6 Desember 2026.

---

## Insight 1: Ketimpangan Akses Internet antar Provinsi Masih Lebar di Balik Rata-rata Nasional

- **Insight:** Pada tahun 2024, rata-rata nasional akses internet sebesar 72.78% menyembunyikan jarak 82.50 poin persentase antara provinsi tertinggi (KEP. RIAU) dan terendah (PAPUA PEGUNUNGAN).
- **Evidence:** Grafik **V2 (Bar Ranking Provinsi)** dan **V3 (Peta Choropleth 38 Provinsi)** tahun 2024 tipe `Perkotaan+Perdesaan`. KEP. RIAU menempati peringkat pertama sebesar 89.26% (+16.48 poin dari nasional), diikuti DKI JAKARTA sebesar 87.84%. Di posisi terbawah terdapat PAPUA PEGUNUNGAN sebesar 6.76% (-66.02 poin dari nasional) dan PAPUA TENGAH sebesar 28.71%.
- **Interpretation:** Evaluasi berbasis angka nasional semata tidak menangkap ketertinggalan ekstrem pada provinsi terbawah, terutama wilayah baru hasil pemekaran di Papua yang baru terukur terpisah pada 2024.
- **Recommendation:** Pemerintah pusat dan daerah perlu memprioritaskan alokasi pembangunan jaringan telekomunikasi dan akses internet publik pada kelompok provinsi peringkat terbawah, dimulai dari PAPUA PEGUNUNGAN dan PAPUA TENGAH.

---

## Insight 2: Kesenjangan Perkotaan dan Perdesaan Sangat Tajam di Wilayah Timur

- **Insight:** Meskipun selisih akses internet perkotaan dan perdesaan nasional menyempit menjadi 15.42 poin pada 2024, kesenjangan di tingkat provinsi masih mencapai 70.32 poin pada PAPUA TENGAH.
- **Evidence:** Grafik **V4 (Dumbbell Chart Kota vs Desa)** tahun 2024 (37 provinsi dengan data lengkap; DKI Jakarta tidak memiliki perdesaan) dan **V1 (Tren Nasional)**. Tiga provinsi dengan kesenjangan terbesar pada 2024 adalah PAPUA TENGAH (82.62% kota vs 12.30% desa, gap 70.32 poin), PAPUA SELATAN (74.09% vs 33.58%, gap 40.51 poin), dan PAPUA (77.56% vs 39.32%, gap 38.24 poin). Sebagai pembanding, kesenjangan terkecil tercatat di LAMPUNG sebesar 5.87 poin. (Catatan kehati-hatian: angka 4 DOB Papua baru tersedia pada 2024 sehingga belum memiliki pembanding tren sebelum pemekaran, sedangkan data KEP. RIAU tahun 2022 memiliki anomali sumber BPS.)
- **Interpretation:** Hambatan akses di provinsi timur terkonsentrasi kuat pada kawasan perdesaan, sementara wilayah perkotaannya relatif jauh lebih tinggi. Kondisi ini menunjukkan persoalan infrastruktur menjangkau desa pedalaman yang bersifat struktural.
- **Recommendation:** Intervensi infrastruktur (BTS, jaringan serat optik, atau konektivitas satelit) dan literasi digital perlu diarahkan secara spesifik ke wilayah perdesaan pada provinsi dengan gap kota-desa di atas 30 poin, bukan hanya memusat di ibu kota provinsi.

---

## Insight 3: Akses Internet Nasional Konsisten Naik 2019-2024 dengan Penyempitan Gap Kota-Desa

- **Insight:** Selama 2019 sampai 2024, akses internet nasional naik 25.09 poin (dari 47.69% menjadi 72.78%) dan kesenjangan perkotaan terhadap perdesaan nasional menyempit sebesar 9.33 poin.
- **Evidence:** Grafik **V1 (Line Chart Tren Nasional)** dan **V8 (Distribusi Boxplot 2019-2024)**. Pada 2019 sampai 2024, akses Perkotaan naik dari 58.59% menjadi 79.13% (+20.54 poin), sedangkan Perdesaan tumbuh lebih cepat dari 33.84% menjadi 63.71% (+29.87 poin). Gap nasional turun dari 24.75 poin (2019) menjadi 15.42 poin (2024). Pada tingkat provinsi, perlu kehati-hatian membaca lonjakan `PAPUA` dari 29.87% (2023) menjadi 62.24% (2024) karena perubahan tersebut merupakan efek pemekaran wilayah DOB, bukan pertumbuhan organik murni.
- **Interpretation:** Pertumbuhan perdesaan yang lebih cepat mendorong penyempitan ketimpangan nasional secara agregat, tetapi pemantauan per provinsi tetap wajib memisahkan pertumbuhan nyata dari perubahan batas administratif.
- **Recommendation:** Pertahankan akselerasi konektivitas perdesaan secara nasional sambil membangun pemantauan terpisah sejak basis 2024 untuk 4 provinsi DOB Papua agar progres tahun-tahun berikutnya dapat diukur secara sebanding.

---

## Insight 4: Provinsi dengan IPM Lebih Tinggi Berkorelasi Positif dengan Akses Internet

- **Insight:** Pada tahun 2024, IPM dan akses internet total memiliki hubungan linier positif yang kuat (r = 0.912, p < 0,001, n = 38), dan dibandingkan tahun 2019 (r = 0.852, n = 34) kekuatannya menguat sebesar 0.061 (nilai |r| naik dari 0.852 menjadi 0.912).
- **Evidence:** Grafik **V5 (Scatter Plot IPM vs Akses Internet)**. Nilai koefisien korelasi Pearson pada 2024 sebesar r = 0.912 (p < 0,001, n = 38), dibandingkan 2019 sebesar r = 0.852 (p < 0,001, n = 34). Pada 2022 dan 2023, perhitungan mengecualikan PAPUA dan PAPUA BARAT (n = 32) demi menjaga kesebandingan wilayah antar tabel BPS. Korelasi ini tidak membuktikan hubungan sebab akibat.
- **Interpretation:** Wilayah dengan capaian pendidikan, kesehatan, dan standar hidup lebih tinggi cenderung memiliki kesiapan dan tingkat adopsi internet yang lebih besar, sementara provinsi ber-IPM rendah menghadapi hambatan ganda pada pembangunan manusia dan akses digital.
- **Recommendation:** Integrasikan program pemerataan akses internet dengan program peningkatan kualitas pendidikan dan literasi digital pada provinsi kategori IPM Rendah dan Sedang, agar penyediaan infrastruktur diikuti pemanfaatan produktif.

---

## Insight 5: Provinsi di Bawah Rata-rata Nasional Terkonsentrasi di Luar Jawa dan Sumatera

- **Insight:** Pada 2024, sebanyak 22 dari 38 provinsi (57.9%) masih berada di bawah rata-rata nasional (72.78%), dengan konsentrasi tertinggi di wilayah Maluku-Papua, Sulawesi, dan Bali-Nusa Tenggara.
- **Evidence:** Grafik **V7 (100% Stacked Bar Proporsi Status Nasional)** dan **V3 (Peta Choropleth)**. Dibandingkan 2019 (24 dari 34 provinsi atau 70.6% di bawah rata-rata nasional), sebaran provinsi di bawah rata-rata pada 2024 menurut wilayah pulau adalah: Sumatera: 4 dari 10 provinsi (40.0%); Jawa: 1 dari 6 provinsi (16.7%); Bali-Nusa Tenggara: 2 dari 3 provinsi (66.7%); Kalimantan: 1 dari 5 provinsi (20.0%); Sulawesi: 6 dari 6 provinsi (100.0%); Maluku-Papua: 8 dari 8 provinsi (100.0%). Daftar 22 provinsi di bawah rata-rata nasional 2024: JAMBI, KALIMANTAN BARAT, BENGKULU, SUMATERA SELATAN, SULAWESI TENGGARA, SULAWESI SELATAN, JAWA TIMUR, NUSA TENGGARA BARAT, SULAWESI UTARA, SULAWESI BARAT, GORONTALO, PAPUA BARAT DAYA, PAPUA BARAT, ACEH, SULAWESI TENGAH, PAPUA, MALUKU, MALUKU UTARA, NUSA TENGGARA TIMUR, PAPUA SELATAN, PAPUA TENGAH, PAPUA PEGUNUNGAN. (Catatan etika: proporsi jumlah provinsi tidak sama dengan proporsi jumlah penduduk karena bobot penduduk tiap provinsi berbeda.)
- **Interpretation:** Ketertinggalan akses internet membentuk pola spasial regional yang jelas, sehingga strategi pemerataan perlu dirancang lintas provinsi per koridor wilayah pulau, bukan sekadar bantuan parsial.
- **Recommendation:** Gunakan pendekatan prioritas regional berbasis koridor wilayah (terutama Maluku-Papua, Sulawesi, dan Bali-Nusa Tenggara) untuk sinkronisasi proyek tulang punggung jaringan antarprovinsi.

---

## Insight 6 (Cadangan): Tingkat Kemiskinan Berkorelasi Negatif dengan Akses Internet

- **Insight:** Pada tahun 2024, persentase penduduk miskin (P0 Semester 1 Maret) berkorelasi negatif dengan akses internet total (r = -0.877, p < 0,001, n = 38), dan dibandingkan tahun 2019 (r = -0.647, n = 34) kekuatannya menguat sebesar 0.230 (nilai |r| naik dari 0.647 menjadi 0.877).
- **Evidence:** Grafik **V6 (Scatter Plot Kemiskinan P0 Maret vs Akses Internet)**. Kedua dataset memiliki cakupan wilayah seragam (34 provinsi pada 2019 sampai 2023 dan 38 provinsi pada 2024). Korelasi tidak membuktikan sebab akibat.
- **Interpretation:** Provinsi dengan tingkat kemiskinan tinggi cenderung memiliki persentase pengguna internet lebih rendah, yang mengindikasikan bahwa hambatan keterjangkauan perangkat dan biaya akses berpotensi ikut membatasi adopsi internet selain faktor ketersediaan sinyal.
- **Recommendation:** Lengkapi pembangunan infrastruktur fisik dengan skema akses internet publik gratis di fasilitas pendidikan dan desa pada provinsi berkemiskinan tinggi.

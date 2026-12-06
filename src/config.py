from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
DATASET_DIR = ROOT_DIR / "dataset"
CLEAN_DIR = ROOT_DIR / "data_clean"
DOCS_DIR = ROOT_DIR / "docs"
GEOJSON_PATH = DATASET_DIR / "indonesia-38-provinces.geojson"

TAHUN_LIST = [2019, 2020, 2021, 2022, 2023, 2024]
TIPE_DAERAH_ORDER = ["Perkotaan", "Perdesaan", "Perkotaan+Perdesaan"]
WILAYAH_ORDER = [
    "Sumatera",
    "Jawa",
    "Bali-Nusa Tenggara",
    "Kalimantan",
    "Sulawesi",
    "Maluku-Papua",
]

DOB_PAPUA = [
    "PAPUA BARAT DAYA",
    "PAPUA SELATAN",
    "PAPUA TENGAH",
    "PAPUA PEGUNUNGAN",
]
PAPUA_INDUK = ["PAPUA", "PAPUA BARAT"]

IPM_ALIAS = {
    "KEPULAUAN RIAU": "KEP. RIAU",
    "D I YOGYAKARTA": "DI YOGYAKARTA",
}

PROVINCE_META = [
    ("ACEH", "Aceh", "Sumatera"),
    ("SUMATERA UTARA", "Sumatera Utara", "Sumatera"),
    ("SUMATERA BARAT", "Sumatera Barat", "Sumatera"),
    ("RIAU", "Riau", "Sumatera"),
    ("JAMBI", "Jambi", "Sumatera"),
    ("SUMATERA SELATAN", "Sumatera Selatan", "Sumatera"),
    ("BENGKULU", "Bengkulu", "Sumatera"),
    ("LAMPUNG", "Lampung", "Sumatera"),
    ("KEP. BANGKA BELITUNG", "Kepulauan Bangka Belitung", "Sumatera"),
    ("KEP. RIAU", "Kepulauan Riau", "Sumatera"),
    ("DKI JAKARTA", "DKI Jakarta", "Jawa"),
    ("JAWA BARAT", "Jawa Barat", "Jawa"),
    ("JAWA TENGAH", "Jawa Tengah", "Jawa"),
    ("DI YOGYAKARTA", "Daerah Istimewa Yogyakarta", "Jawa"),
    ("JAWA TIMUR", "Jawa Timur", "Jawa"),
    ("BANTEN", "Banten", "Jawa"),
    ("BALI", "Bali", "Bali-Nusa Tenggara"),
    ("NUSA TENGGARA BARAT", "Nusa Tenggara Barat", "Bali-Nusa Tenggara"),
    ("NUSA TENGGARA TIMUR", "Nusa Tenggara Timur", "Bali-Nusa Tenggara"),
    ("KALIMANTAN BARAT", "Kalimantan Barat", "Kalimantan"),
    ("KALIMANTAN TENGAH", "Kalimantan Tengah", "Kalimantan"),
    ("KALIMANTAN SELATAN", "Kalimantan Selatan", "Kalimantan"),
    ("KALIMANTAN TIMUR", "Kalimantan Timur", "Kalimantan"),
    ("KALIMANTAN UTARA", "Kalimantan Utara", "Kalimantan"),
    ("SULAWESI UTARA", "Sulawesi Utara", "Sulawesi"),
    ("SULAWESI TENGAH", "Sulawesi Tengah", "Sulawesi"),
    ("SULAWESI SELATAN", "Sulawesi Selatan", "Sulawesi"),
    ("SULAWESI TENGGARA", "Sulawesi Tenggara", "Sulawesi"),
    ("GORONTALO", "Gorontalo", "Sulawesi"),
    ("SULAWESI BARAT", "Sulawesi Barat", "Sulawesi"),
    ("MALUKU", "Maluku", "Maluku-Papua"),
    ("MALUKU UTARA", "Maluku Utara", "Maluku-Papua"),
    ("PAPUA BARAT", "Papua Barat", "Maluku-Papua"),
    ("PAPUA BARAT DAYA", "Papua Barat Daya", "Maluku-Papua"),
    ("PAPUA", "Papua", "Maluku-Papua"),
    ("PAPUA SELATAN", "Papua Selatan", "Maluku-Papua"),
    ("PAPUA TENGAH", "Papua Tengah", "Maluku-Papua"),
    ("PAPUA PEGUNUNGAN", "Papua Pegunungan", "Maluku-Papua"),
]

PROVINCE_ORDER = [row[0] for row in PROVINCE_META]
PROVINCE_TO_GEO = {bps: geo for bps, geo, _ in PROVINCE_META}
GEO_TO_PROVINCE = {geo: bps for bps, geo, _ in PROVINCE_META}
PROVINCE_TO_REGION = {bps: reg for bps, _, reg in PROVINCE_META}

EXPECTED_REGION_COUNTS = {
    "Sumatera": 10,
    "Jawa": 6,
    "Bali-Nusa Tenggara": 3,
    "Kalimantan": 5,
    "Sulawesi": 6,
    "Maluku-Papua": 8,
}

_actual_region_counts = {}
for _reg in PROVINCE_TO_REGION.values():
    _actual_region_counts[_reg] = _actual_region_counts.get(_reg, 0) + 1
assert len(PROVINCE_ORDER) == 38, "Jumlah provinsi kanonik harus 38"
assert _actual_region_counts == EXPECTED_REGION_COUNTS, "Distribusi wilayah_pulau tidak sesuai"

LONG_COLUMNS = [
    "tahun",
    "provinsi",
    "provinsi_geo",
    "wilayah_pulau",
    "tipe_daerah",
    "persen_internet",
    "persen_internet_nasional",
    "selisih_dari_nasional",
    "status_vs_nasional",
    "gap_kota_desa",
    "ipm",
    "kategori_ipm",
    "persen_miskin",
    "flag_anomali_internet",
    "catatan_data",
]

NASIONAL_COLUMNS = [
    "tahun",
    "tipe_daerah",
    "persen_internet",
    "persen_miskin",
    "ipm",
    "gap_kota_desa",
]

DESIGN_READ = (
    "Reading this as: Editorial vintage-modern public-data dashboard for university evaluators "
    "and policy readers, inspired by OldSoul Construction, dial ENERGY 2 / RHYTHM 3 / MOTION 1."
)

DESIGN_REASONS = {
    "palet_monokrom_hangat": "Kanvas --bone (#DEDFD3) dan --ink (#1E1E1C) dengan aksen tunggal terakota (#C4561A) memusatkan perhatian pada peta, headline, dan data terpenting.",
    "mode_gelap_inversi": "Mode Gelap membalik kanvas ke --ink (#1E1E1C) dan teks ke --bone (#DEDFD3) sambil menjaga kontras WCAG AA (>= 4,5:1) di seluruh grafik.",
    "tipografi_editorial": "Archivo Heavy (900) untuk headline raksasa, Instrument Serif untuk cap logo editorial, dan Archivo UI (400/600) dengan label kapital berkurung dimuat lokal luring.",
    "kombinasi_marker_monokrom": "Scatter 6 wilayah pulau memadukan 6 bentuk marker berbeda dengan gradasi monokrom plus 1 aksen terakota pada Maluku-Papua agar tetap ramah buta warna.",
    "radius_terkendali": "Bentuk pil (9999px) dibatasi pada kapsul CTA utama; panel dan kontrol memakai sudut tajam 2px-4px sesuai bahasa editorial cetak.",
    "tekstur_grain": "Overlay noise feTurbulence tipis (7%, pointer-events: none) memberi tekstur kertas tanpa mengganggu keterbacaan angka.",
}

THEMES = {
    "Terang": {
        "bg": "#F6F5F0",
        "surface": "#FFFFFF",
        "paper": "#ECEAE2",
        "ink": "#161614",
        "ink_2": "#3D3C37",
        "border": "#D8D5CB",
        "gray_hi": "#E3E0D6",
        "grid": "rgba(140, 138, 128, 0.25)",
        "text": "#161614",
        "text_muted": "#636159",
        "photo_top": "#161614",
        "accent": "#C4561A",
        "accent_text_ui": "#A3420F",
        "series_main": "#161614",
        "series_comp": "#636159",
        "series_total": "#3D3C37",
        "muted_bar": "#D8D5CB",
        "muted_bar_text": "#161614",
        "main_bar_text": "#F6F5F0",
        "neutral": "#3D3C37",
        "no_data": "#E3E0D6",
        "accent_text": "#FFFFFF",
        "map_scale": [
            [0.0, "#ECEAE2"],
            [0.25, "#C7C4B8"],
            [0.5, "#8C8A80"],
            [0.75, "#4A4943"],
            [1.0, "#161614"],
        ],
        "region_styles": {
            "Sumatera": {"color": "#1E1E1C", "symbol": "circle"},
            "Jawa": {"color": "#3A3A36", "symbol": "square"},
            "Bali-Nusa Tenggara": {"color": "#52524C", "symbol": "triangle-up"},
            "Kalimantan": {"color": "#6E6E68", "symbol": "diamond"},
            "Sulawesi": {"color": "#1E1E1C", "symbol": "x"},
            "Maluku-Papua": {"color": "#C4561A", "symbol": "star"},
        },
        "region_colors": {
            "Sumatera": "#1E1E1C",
            "Jawa": "#3A3A36",
            "Bali-Nusa Tenggara": "#52524C",
            "Kalimantan": "#6E6E68",
            "Sulawesi": "#1E1E1C",
            "Maluku-Papua": "#C4561A",
        },
    },
    "Gelap": {
        "bg": "#111210",
        "surface": "#1A1B18",
        "paper": "#242521",
        "ink": "#F2F0E8",
        "ink_2": "#C8C5BA",
        "border": "#2E302B",
        "gray_hi": "#2B2D28",
        "grid": "rgba(157, 155, 144, 0.22)",
        "text": "#F2F0E8",
        "text_muted": "#9D9B90",
        "photo_top": "#0B0C0A",
        "accent": "#E87A3E",
        "accent_text_ui": "#F08A52",
        "series_main": "#F2F0E8",
        "series_comp": "#9D9B90",
        "series_total": "#C8C5BA",
        "muted_bar": "#3A3B35",
        "muted_bar_text": "#F2F0E8",
        "main_bar_text": "#111210",
        "neutral": "#C8C5BA",
        "no_data": "#242521",
        "accent_text": "#111210",
        "map_scale": [
            [0.0, "#2E2E2A"],
            [0.25, "#4E4E48"],
            [0.5, "#7E7F76"],
            [0.75, "#B8B9AE"],
            [1.0, "#DEDFD3"],
        ],
        "region_styles": {
            "Sumatera": {"color": "#DEDFD3", "symbol": "circle"},
            "Jawa": {"color": "#C4C5B9", "symbol": "square"},
            "Bali-Nusa Tenggara": {"color": "#A3A499", "symbol": "triangle-up"},
            "Kalimantan": {"color": "#8F8F8A", "symbol": "diamond"},
            "Sulawesi": {"color": "#DEDFD3", "symbol": "x"},
            "Maluku-Papua": {"color": "#EA7A3C", "symbol": "star"},
        },
        "region_colors": {
            "Sumatera": "#DEDFD3",
            "Jawa": "#C4C5B9",
            "Bali-Nusa Tenggara": "#A3A499",
            "Kalimantan": "#8F8F8A",
            "Sulawesi": "#DEDFD3",
            "Maluku-Papua": "#EA7A3C",
        },
    },
}

TANGGAL_AKSES = "6 Desember 2026"

SUMBER_DATA = [
    {
        "nama": "Persentase Penduduk Berumur 5 Tahun ke Atas yang Mengakses Internet Selama Tiga Bulan Terakhir menurut Provinsi dan Tipe Daerah",
        "penerbit": "BPS (Susenas)",
        "url": "https://www.bps.go.id/id/statistics-table/2/NjU2IzI=/persentase-penduduk-berumur-5-tahun-ke-atas-yang-mengakses-internet-selama-tiga-bulan-terakhir--menurut-provinsi-dan-tipe-daerah-.html",
        "tanggal_akses": TANGGAL_AKSES,
    },
    {
        "nama": "[Metode Baru] Indeks Pembangunan Manusia (IPM) menurut Provinsi",
        "penerbit": "BPS",
        "url": "https://www.bps.go.id/id/statistics-table/2/NDk0IzI=/-metode-baru--indeks-pembangunan-manusia-menurut-provinsi.html",
        "tanggal_akses": TANGGAL_AKSES,
    },
    {
        "nama": "Persentase Penduduk Miskin (P0) Menurut Provinsi dan Daerah (Semester 1, Maret)",
        "penerbit": "BPS (Susenas)",
        "url": "https://www.bps.go.id/id/statistics-table/2/MTkyIzI=/persentase-penduduk-miskin--p0--menurut-provinsi-dan-daerah.html",
        "tanggal_akses": TANGGAL_AKSES,
    },
    {
        "nama": "Batas Wilayah Administrasi 38 Provinsi Indonesia (GeoJSON)",
        "penerbit": "denyherianto (GitHub, lisensi CC BY 4.0)",
        "url": "https://github.com/denyherianto/indonesia-geojson-topojson-maps-with-38-provinces",
        "tanggal_akses": "5 Desember 2026",
    },
]

CATATAN_KEPRIAU_2022 = (
    "KEP. RIAU 2022: nilai Perdesaan (94,95) dan Total (82,40) pada tabel sumber BPS "
    "tidak konsisten secara matematis. Ditampilkan apa adanya."
)

CATATAN_V5_2022_2023 = (
    "Pada 2022 sampai 2023, Papua dan Papua Barat dikecualikan dari korelasi IPM dan akses internet "
    "karena perbedaan tahun pemisahan DOB antara kedua tabel BPS."
)

DATA_DICTIONARY_ROWS = [
    ("tahun", "int", "BPS", "Tahun pencatatan (2019 sampai 2024)", "Tidak boleh kosong"),
    ("provinsi", "str", "BPS", "Nama provinsi kanonik huruf kapital sesuai BPS", "Tidak boleh kosong"),
    ("provinsi_geo", "str", "GeoJSON", "Nama provinsi Title Case sesuai properties.PROVINSI untuk join peta (KODE_PROV tidak unik pada wilayah Papua)", "Tidak boleh kosong"),
    ("wilayah_pulau", "str", "Turunan", "Pengelompokan 6 wilayah pulau: Sumatera, Jawa, Bali-Nusa Tenggara, Kalimantan, Sulawesi, Maluku-Papua", "Tidak boleh kosong"),
    ("tipe_daerah", "str", "BPS", "Klasifikasi wilayah: Perkotaan, Perdesaan, atau Perkotaan+Perdesaan (grup Jumlah Kemiskinan disamakan ke Perkotaan+Perdesaan)", "Tidak boleh kosong"),
    ("persen_internet", "float", "BPS", "Persentase penduduk usia 5 tahun ke atas yang mengakses internet dalam 3 bulan terakhir (persen)", "NaN jika '-' (DKI Perdesaan dan 4 DOB Papua 2019-2023)"),
    ("persen_internet_nasional", "float", "BPS", "Nilai baris INDONESIA pada tahun dan tipe daerah yang sama (persen)", "Tidak boleh kosong"),
    ("selisih_dari_nasional", "float", "Turunan", "persen_internet dikurangi persen_internet_nasional (poin persentase)", "NaN jika persen_internet NaN"),
    ("status_vs_nasional", "str", "Turunan", "Di atas rata-rata bila selisih > 0, Di bawah rata-rata bila selisih <= 0", "NaN jika selisih NaN"),
    ("gap_kota_desa", "float", "Turunan", "Perkotaan dikurangi Perdesaan pada provinsi dan tahun yang sama (poin persentase); nilai diulang pada 3 tipe daerah", "NaN jika salah satu tipe NaN (DKI Jakarta dan DOB Papua 2019-2023)"),
    ("ipm", "float", "BPS", "Indeks Pembangunan Manusia [Metode Baru] provinsi seri SP2010 (indeks); nilai diulang pada 3 tipe daerah", "NaN untuk 4 DOB Papua pada 2019-2021"),
    ("kategori_ipm", "str", "Turunan", "Klasifikasi BPS: Sangat tinggi (>=80), Tinggi (70-<80), Sedang (60-<70), Rendah (<60)", "NaN jika ipm NaN"),
    ("persen_miskin", "float", "BPS", "Persentase penduduk miskin (P0) Semester 1 Maret menurut provinsi dan tipe daerah (persen)", "NaN jika '-' (DKI Perdesaan dan 4 DOB Papua 2019-2023)"),
    ("flag_anomali_internet", "bool", "Turunan", "Penanda True khusus KEP. RIAU tahun 2022 (3 baris) akibat ketidakkonsistenan matematis sumber BPS", "Tidak boleh kosong"),
    ("catatan_data", "str", "Turunan", "Catatan konteks data untuk provinsi dan tahun tertentu (DOB Papua, DKI Jakarta, KEP. RIAU 2022)", "String kosong jika tidak ada catatan"),
]

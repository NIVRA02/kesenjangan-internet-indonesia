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
    "gradien_perseptual_kontinu": "Skala kontinu 7-stop (Vermilion -> Amber -> Teal -> Biru Kobalt) menghilangkan patahan warna biner di sekitar rata-rata nasional.",
}

CONTINUOUS_SCALE_LIGHT = [
    (0.00, "#B83308"),
    (0.18, "#DF651A"),
    (0.38, "#E3A02B"),
    (0.55, "#4E9DA6"),
    (0.72, "#1F78B4"),
    (0.86, "#0B5394"),
    (1.00, "#072F5F"),
]

CONTINUOUS_SCALE_DARK = [
    (0.00, "#E04F26"),
    (0.18, "#F27D31"),
    (0.38, "#F0B443"),
    (0.55, "#4AB3BE"),
    (0.72, "#3B97D3"),
    (0.86, "#56B4E9"),
    (1.00, "#93C5FD"),
]


def sample_continuous_color(pct: float, tema: str = "Terang") -> str:
    """Interpolasi linear warna pada skala perseptual kontinu 0-100%."""
    stops = CONTINUOUS_SCALE_DARK if tema == "Gelap" else CONTINUOUS_SCALE_LIGHT
    t = max(0.0, min(1.0, float(pct) / 100.0))
    for idx in range(len(stops) - 1):
        p0, c0 = stops[idx]
        p1, c1 = stops[idx + 1]
        if t <= p1:
            ratio = (t - p0) / max(p1 - p0, 1e-9)
            r0, g0, b0 = int(c0[1:3], 16), int(c0[3:5], 16), int(c0[5:7], 16)
            r1, g1, b1 = int(c1[1:3], 16), int(c1[3:5], 16), int(c1[5:7], 16)
            r = round(r0 + (r1 - r0) * ratio)
            g = round(g0 + (g1 - g0) * ratio)
            b = round(b0 + (b1 - b0) * ratio)
            return f"#{r:02X}{g:02X}{b:02X}"
    return stops[-1][1]

THEMES = {
    "Terang": {
        "bg": "#F4F0E6",
        "surface": "#FFFFFF",
        "paper": "#EAE4D3",
        "ink": "#111111",
        "ink_2": "#262624",
        "border": "#111111",
        "gray_hi": "#C9C3B2",
        "grid": "rgba(17, 17, 17, 0.16)",
        "text": "#111111",
        "text_muted": "#4A4842",
        "photo_top": "#111111",
        "pos_color": "#005AB5",
        "pos_text_ui": "#004A99",
        "accent": "#D55E00",
        "accent_text_ui": "#B34700",
        "nb_highlight": "#FFD84D",
        "nb_shadow": "#111111",
        "series_main": "#005AB5",
        "series_comp": "#475569",
        "series_total": "#262624",
        "muted_bar": "#DCE6F2",
        "muted_bar_text": "#111111",
        "main_bar_text": "#FFFFFF",
        "neutral": "#475569",
        "no_data": "#D6D3CD",
        "accent_text": "#FFFFFF",
        "map_scale": [[p, c] for p, c in CONTINUOUS_SCALE_LIGHT],
        "map_scale_diverging": [
            [0.0, "#9E2A0B"],
            [0.2, "#D55E00"],
            [0.35, "#F49D52"],
            [0.45, "#FBE5CE"],
            [0.5, "#F8FAFC"],
            [0.55, "#DCEBFA"],
            [0.65, "#6BAED6"],
            [0.8, "#005AB5"],
            [1.0, "#08306B"],
        ],
        "region_styles": {
            "Sumatera": {"color": "#00796B", "symbol": "circle"},
            "Jawa": {"color": "#005AB5", "symbol": "square"},
            "Bali-Nusa Tenggara": {"color": "#5B5F97", "symbol": "triangle-up"},
            "Kalimantan": {"color": "#B45309", "symbol": "diamond"},
            "Sulawesi": {"color": "#882255", "symbol": "cross"},
            "Maluku-Papua": {"color": "#D55E00", "symbol": "star"},
        },
        "region_colors": {
            "Sumatera": "#00796B",
            "Jawa": "#005AB5",
            "Bali-Nusa Tenggara": "#5B5F97",
            "Kalimantan": "#B45309",
            "Sulawesi": "#882255",
            "Maluku-Papua": "#D55E00",
        },
    },
    "Gelap": {
        "bg": "#141413",
        "surface": "#1F1F1D",
        "paper": "#2A2A27",
        "ink": "#F7F4EB",
        "ink_2": "#DCD8CC",
        "border": "#F7F4EB",
        "gray_hi": "#3D3D38",
        "grid": "rgba(247, 244, 235, 0.16)",
        "text": "#F7F4EB",
        "text_muted": "#B5B1A4",
        "photo_top": "#0D0D0C",
        "pos_color": "#56B4E9",
        "pos_text_ui": "#56B4E9",
        "accent": "#FF6B35",
        "accent_text_ui": "#FF8559",
        "nb_highlight": "#FFD84D",
        "nb_shadow": "#000000",
        "series_main": "#56B4E9",
        "series_comp": "#CBD5E1",
        "series_total": "#DCD8CC",
        "muted_bar": "#263445",
        "muted_bar_text": "#F7F4EB",
        "main_bar_text": "#141413",
        "neutral": "#CBD5E1",
        "no_data": "#2C2C29",
        "accent_text": "#141413",
        "map_scale": [[p, c] for p, c in CONTINUOUS_SCALE_DARK],
        "map_scale_diverging": [
            [0.0, "#FF6B35"],
            [0.2, "#C2410C"],
            [0.35, "#7C2D12"],
            [0.45, "#3A2820"],
            [0.5, "#262624"],
            [0.55, "#1E2D3D"],
            [0.65, "#1E40AF"],
            [0.8, "#3B82F6"],
            [1.0, "#93C5FD"],
        ],
        "region_styles": {
            "Sumatera": {"color": "#2DD4BF", "symbol": "circle"},
            "Jawa": {"color": "#56B4E9", "symbol": "square"},
            "Bali-Nusa Tenggara": {"color": "#A5B4FC", "symbol": "triangle-up"},
            "Kalimantan": {"color": "#FBBF24", "symbol": "diamond"},
            "Sulawesi": {"color": "#F472B6", "symbol": "cross"},
            "Maluku-Papua": {"color": "#FF6B35", "symbol": "star"},
        },
        "region_colors": {
            "Sumatera": "#2DD4BF",
            "Jawa": "#56B4E9",
            "Bali-Nusa Tenggara": "#A5B4FC",
            "Kalimantan": "#FBBF24",
            "Sulawesi": "#F472B6",
            "Maluku-Papua": "#FF6B35",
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

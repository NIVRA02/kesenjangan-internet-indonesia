"""Smoke test end-to-end seluruh aplikasi Streamlit melalui AppTest."""
from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ.setdefault("STREAMLIT_SERVER_HEADLESS", "true")

from streamlit.testing.v1 import AppTest  # noqa: E402


def _find_sidebar_button(at: AppTest, label: str):
    matches = [b for b in at.sidebar.button if b.label == label]
    assert matches, f"Tombol sidebar '{label}' tidak ditemukan: {[b.label for b in at.sidebar.button]}"
    return matches[0]


def test_entrypoint_nav_theme_and_reset():
    at = AppTest.from_file(str(ROOT / "app" / "streamlit_app.py"), default_timeout=25)
    at.run()
    assert not at.exception, f"Entrypoint gagal: {at.exception}"
    assert at.session_state["tema"] == "Terang"
    assert at.session_state["lang"] == "ID"

    # Toggle tema lewat tombol top-bar ◐ / ◑ (pola _pending_tema).
    at.button(key="nav_theme_overview").click().run()
    assert not at.exception, f"Toggle top-bar ke Gelap gagal: {at.exception}"
    assert at.session_state["tema"] == "Gelap"

    at.button(key="nav_theme_overview").click().run()
    assert not at.exception, f"Toggle top-bar kembali ke Terang gagal: {at.exception}"
    assert at.session_state["tema"] == "Terang"

    # Toggle tema lewat sidebar radio.
    at.sidebar.radio(key="tema").set_value("Gelap").run()
    assert not at.exception, f"Toggle sidebar Gelap gagal: {at.exception}"
    assert at.session_state["tema"] == "Gelap"
    at.sidebar.radio(key="tema").set_value("Terang").run()
    assert not at.exception, f"Toggle sidebar Terang gagal: {at.exception}"
    assert at.session_state["tema"] == "Terang"

    # Toggle bahasa ID -> EN -> ID.
    at.button(key="nav_lang_overview").click().run()
    assert not at.exception, f"Toggle bahasa EN gagal: {at.exception}"
    assert at.session_state["lang"] == "EN"
    at.button(key="nav_lang_overview").click().run()
    assert not at.exception, f"Toggle bahasa ID gagal: {at.exception}"
    assert at.session_state["lang"] == "ID"

    # Reset filter lewat tombol ATUR ULANG FILTER.
    at.sidebar.select_slider(key="tahun").set_value(2022).run()
    assert not at.exception
    _find_sidebar_button(at, "ATUR ULANG FILTER").click().run()
    assert not at.exception, f"Reset filter gagal: {at.exception}"
    assert at.session_state["tahun"] == 2024

    # CTA Hero -> navigasi ke halaman Analysis.
    at.button(key="hero_cta_analysis").click().run()
    assert not at.exception, f"Klik CTA Hero ke Analysis gagal: {at.exception}"

    # Pastikan tema Gelap aman juga di halaman Analysis.
    at.button(key="nav_theme_analysis").click().run()
    assert not at.exception, f"Toggle tema di Analysis gagal: {at.exception}"
    assert at.session_state["tema"] == "Gelap"


def _switch_registered_page(at: AppTest, target: str) -> None:
    for page_hash, info in at._registered_pages.items():
        if str(info.get("url_pathname", "")).lower() == target.lower() or str(info.get("page_name", "")).lower() == target.lower():
            at._page_hash = page_hash
            at.run()
            return
    raise AssertionError(f"Halaman '{target}' tidak ditemukan di _registered_pages: {at._registered_pages}")


def test_all_views_matrix():
    # Uji 3 halaman x 3 tahun x 3 tipe_daerah (27 skenario) melalui AppTest.
    at = AppTest.from_file(str(ROOT / "app" / "streamlit_app.py"), default_timeout=25)
    at.run()
    assert not at.exception, f"Render awal gagal: {at.exception}"

    for page_name in ("Overview", "analysis", "geographic"):
        _switch_registered_page(at, page_name)
        assert not at.exception, f"Halaman {page_name} gagal di render awal: {at.exception}"

        for tahun in (2019, 2022, 2024):
            at.sidebar.select_slider(key="tahun").set_value(tahun).run()
            assert not at.exception, f"{page_name} tahun={tahun} error: {at.exception}"
            for tipe in ("Perkotaan", "Perdesaan", "Perkotaan+Perdesaan"):
                at.sidebar.radio(key="tipe_daerah").set_value(tipe).run()
                assert not at.exception, f"{page_name} tahun={tahun}, tipe={tipe} error: {at.exception}"


def test_geographic_detail_selection():
    at = AppTest.from_file(str(ROOT / "app" / "streamlit_app.py"), default_timeout=25)
    at.run()
    _switch_registered_page(at, "geographic")
    assert not at.exception, f"Geographic gagal: {at.exception}"

    # Pilih provinsi berbeda dan verifikasi sinkronisasi sorotan tanpa duplikasi dropdown.
    at.sidebar.selectbox(key="provinsi_sorotan").set_value("ACEH").run()
    assert not at.exception
    assert at.session_state["provinsi_terpilih"] == "ACEH"

    at.selectbox(key="provinsi_terpilih").set_value("DKI JAKARTA").run()
    assert not at.exception, f"Selectbox provinsi di Geographic gagal: {at.exception}"
    assert at.session_state["provinsi_sorotan"] == "DKI JAKARTA"

    # Pilih provinsi di luar pulau terfilter (misal hanya Jawa, pilih ACEH) agar tetap render bersih.
    at.sidebar.multiselect(key="wilayah_pulau").set_value(["Jawa"]).run()
    assert not at.exception
    at.selectbox(key="provinsi_terpilih").set_value("ACEH").run()
    assert not at.exception, f"Detail lintas filter pulau error: {at.exception}"


if __name__ == "__main__":
    test_entrypoint_nav_theme_and_reset()
    test_all_views_matrix()
    test_geographic_detail_selection()
    print("SEMUA SMOKE TEST STREAMLIT BERHASIL (27 skenario + nav/tema/lang/reset + detail).")

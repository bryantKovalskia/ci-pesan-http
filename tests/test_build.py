"""Pengujian untuk skrip build situs statis (scripts/build.py)."""
from __future__ import annotations

import importlib.util
import json
import shutil
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("build_situs", ROOT / "scripts" / "build.py")
build = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(build)


def test_render_template_mengganti_seluruh_placeholder():
    teks = "Halo {{APP_NAME}}, versi {{APP_VERSION}} di {{APP_ENV}}!"
    hasil = build.render_template(
        teks, {"APP_NAME": "Pesan HTTP", "APP_VERSION": "1.0.0", "APP_ENV": "production"}
    )
    assert hasil == "Halo Pesan HTTP, versi 1.0.0 di production!"


def test_render_template_menolak_placeholder_tak_dikenal():
    with pytest.raises(KeyError, match="RAHASIA"):
        build.render_template("Isi: {{RAHASIA}}", {"APP_NAME": "Pesan HTTP"})


def test_build_site_menghasilkan_html_dan_aset_lengkap(tmp_path):
    env = {
        "APP_NAME": "Pesan HTTP",
        "APP_ENV": "production",
        "APP_VERSION": "1.2.3",
        "APP_COMMIT": "abcdef1234567890",
        "BUILD_NUMBER": "7",
    }
    tujuan = tmp_path / "dist"
    info = build.build_site(ROOT / "web", tujuan, env=env)

    html = (tujuan / "index.html").read_text(encoding="utf-8")
    assert "{{" not in html
    assert "Pesan HTTP" in html
    assert "production" in html
    assert "v1.2.3" in html
    assert "abcdef1" in html
    assert "#7" in html
    assert (tujuan / "assets" / "styles.css").is_file()
    assert (tujuan / "assets" / "app.js").is_file()
    assert (tujuan / "assets" / "logic.js").is_file()
    assert (tujuan / "favicon.svg").is_file()
    assert (tujuan / ".nojekyll").is_file()

    manifest = json.loads((tujuan / "build-info.json").read_text(encoding="utf-8"))
    assert manifest["versi"] == "1.2.3"
    assert manifest["commit"] == "abcdef1"
    assert manifest["build_number"] == "7"
    assert "index.html" in manifest["berkas"]
    assert info["asset_css_sha256"] == manifest["asset_css_sha256"]


def test_build_site_menolak_placeholder_tak_dikenal_di_html(tmp_path):
    sumber = tmp_path / "web"
    shutil.copytree(ROOT / "web", sumber)
    (sumber / "index.html").write_text("<p>{{RAHASIA}}</p>", encoding="utf-8")

    with pytest.raises(KeyError, match="RAHASIA"):
        build.build_site(sumber, tmp_path / "dist", env={})

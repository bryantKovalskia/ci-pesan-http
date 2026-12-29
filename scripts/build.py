#!/usr/bin/env python3
"""Build situs statis Pesan HTTP untuk GitHub Pages.

Tahap Build di pipeline:
1. Merender placeholder pada ``web/index.html`` dengan konfigurasi dari
   environment/variables (nama aplikasi, environment, versi, commit, build).
2. Menyalin aset CSS, JavaScript, dan favicon ke folder ``dist/``.
3. Menulis ``build-info.json`` sebagai jejak build yang dapat diaudit.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

PLACEHOLDER_RE = re.compile(r"\{\{([A-Z0-9_]+)\}\}")
REQUIRED_FILES = ("index.html", "styles.css", "app.js", "logic.js", "favicon.svg")
ASSETS = {
    "styles.css": "assets/styles.css",
    "app.js": "assets/app.js",
    "logic.js": "assets/logic.js",
}


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def render_template(teks: str, konteks: dict[str, str]) -> str:
    """Ganti seluruh placeholder ``{{NAMA}}``; gagal bila ada yang tak dikenal."""
    def ganti(match: re.Match[str]) -> str:
        kunci = match.group(1)
        if kunci not in konteks:
            raise KeyError(f"Placeholder tidak dikenal: {{{{{kunci}}}}}")
        return str(konteks[kunci])

    hasil = PLACEHOLDER_RE.sub(ganti, teks)
    sisa = PLACEHOLDER_RE.search(hasil)
    if sisa:
        raise ValueError(f"Masih ada placeholder yang belum terganti: {sisa.group(0)}")
    return hasil


def _nilai_env(env: dict[str, str], nama: str, bawaan: str) -> str:
    nilai = str(env.get(nama, "") or "").strip()
    return nilai or bawaan


def buat_konteks(env: dict[str, str], sumber: Path) -> dict[str, str]:
    commit = _nilai_env(env, "APP_COMMIT", "local")
    css_hash = sha256_file(sumber / "styles.css")[:8]
    js_digest = hashlib.sha256()
    for berkas in ("app.js", "logic.js"):
        js_digest.update((sumber / berkas).read_bytes())
    return {
        "APP_NAME": _nilai_env(env, "APP_NAME", "Pesan HTTP"),
        "APP_ENV": _nilai_env(env, "APP_ENV", "production"),
        "APP_VERSION": _nilai_env(env, "APP_VERSION", "1.0.0"),
        "APP_COMMIT": commit[:7],
        "BUILD_NUMBER": _nilai_env(env, "BUILD_NUMBER", "lokal"),
        "ASSET_CSS_HASH": css_hash,
        "ASSET_JS_HASH": js_digest.hexdigest()[:8],
    }


def build_site(source: str | Path, output: str | Path, env: dict[str, str] | None = None) -> dict:
    """Bangun situs ke folder ``output`` dan kembalikan manifest build."""
    sumber = Path(source)
    tujuan = Path(output)
    lingkungan = os.environ if env is None else env

    hilang = [nama for nama in REQUIRED_FILES if not (sumber / nama).is_file()]
    if hilang:
        raise FileNotFoundError(f"Berkas sumber tidak ditemukan: {', '.join(hilang)}")

    konteks = buat_konteks(lingkungan, sumber)
    html = render_template((sumber / "index.html").read_text(encoding="utf-8"), konteks)

    if tujuan.exists():
        shutil.rmtree(tujuan)
    (tujuan / "assets").mkdir(parents=True)

    (tujuan / "index.html").write_text(html, encoding="utf-8", newline="\n")
    for asal, target in ASSETS.items():
        shutil.copyfile(sumber / asal, tujuan / target)
    shutil.copyfile(sumber / "favicon.svg", tujuan / "favicon.svg")
    (tujuan / ".nojekyll").write_text("", encoding="utf-8")

    berkas = sorted(
        str(p.relative_to(tujuan)).replace("\\", "/")
        for p in tujuan.rglob("*")
        if p.is_file()
    )
    info = {
        "aplikasi": konteks["APP_NAME"],
        "environment": konteks["APP_ENV"],
        "versi": konteks["APP_VERSION"],
        "commit": konteks["APP_COMMIT"],
        "build_number": konteks["BUILD_NUMBER"],
        "dibangun_pada_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "asset_css_sha256": hashlib.sha256((tujuan / ASSETS["styles.css"]).read_bytes()).hexdigest(),
        "asset_js_sha256": hashlib.sha256(
            (tujuan / ASSETS["app.js"]).read_bytes() + (tujuan / ASSETS["logic.js"]).read_bytes()
        ).hexdigest(),
        "berkas": berkas + ["build-info.json"],
    }
    (tujuan / "build-info.json").write_text(
        json.dumps(info, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n"
    )
    return info


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build situs statis Pesan HTTP")
    parser.add_argument("--source", default="web", help="folder sumber (default: web)")
    parser.add_argument("--output", default="dist", help="folder keluaran (default: dist)")
    args = parser.parse_args(argv)

    try:
        info = build_site(args.source, args.output)
    except Exception as galat:  # tampilkan pesan ringkas untuk log CI
        print(f"BUILD GAGAL: {galat}", file=sys.stderr)
        return 1

    print("Build selesai: %s/" % args.output)
    print(f"  Aplikasi : {info['aplikasi']} v{info['versi']} ({info['environment']})")
    print(f"  Commit   : {info['commit']} | build #{info['build_number']}")
    print("  Berkas   : " + ", ".join(info["berkas"]))
    print(f"  CSS sha  : {info['asset_css_sha256'][:16]}...")
    print(f"  JS sha   : {info['asset_js_sha256'][:16]}...")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

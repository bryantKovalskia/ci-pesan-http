"""Integration test untuk endpoint HTTP (src/server.py).

Server dijalankan pada port bebas di dalam thread terpisah, sehingga
pengujian tidak bergantung pada server yang sedang berjalan di port 8000.
"""
import json
import threading
from urllib import error, request

import pytest

import server as server_module
from pesan import KotakPesan


@pytest.fixture()
def alamat_server():
    server_module.Handler.kotak = KotakPesan()
    httpd = server_module.buat_server(port=0)
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()

    host, port = httpd.server_address[:2]
    try:
        yield f"http://{host}:{port}/pesan"
    finally:
        httpd.shutdown()
        httpd.server_close()
        thread.join(timeout=5)


def kirim_post(url, data):
    body = json.dumps(data).encode("utf-8")
    req = request.Request(url, data=body, headers={"Content-Type": "application/json"})
    try:
        with request.urlopen(req, timeout=5) as res:
            return res.status, json.load(res)
    except error.HTTPError as exc:
        return exc.code, json.load(exc)


def ambil_get(url):
    try:
        with request.urlopen(url, timeout=5) as res:
            return res.status, json.load(res)
    except error.HTTPError as exc:
        return exc.code, json.load(exc)


def test_post_valid_201(alamat_server):
    status, body = kirim_post(alamat_server, {"nama": "Budi", "isi": "Halo"})

    assert status == 201
    assert body["status"] == "Pesan diterima"


def test_post_tidak_valid_400(alamat_server):
    status, body = kirim_post(alamat_server, {"nama": "Budi"})

    assert status == 400
    assert body["error"] == "Data tidak valid"


def test_get_menampilkan_pesan(alamat_server):
    kirim_post(alamat_server, {"nama": "Budi", "isi": "Halo"})

    status, body = ambil_get(alamat_server)

    assert status == 200
    assert body["pesan"] == [{"nama": "Budi", "isi": "Halo"}]


def test_get_tanpa_pesan(alamat_server):
    status, body = ambil_get(alamat_server)

    assert status == 200
    assert body["pesan"] == []


def test_alamat_tidak_dikenal_404(alamat_server):
    url = alamat_server.replace("/pesan", "/salah")

    status, body = ambil_get(url)

    assert status == 404
    assert body["error"] == "Alamat tidak ditemukan"

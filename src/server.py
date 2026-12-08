"""Server HTTP sederhana untuk berkirim pesan.

Jalankan dari folder utama proyek:

    python src/server.py
"""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from pesan import KotakPesan

HOST, PORT = "127.0.0.1", 8000


class Handler(BaseHTTPRequestHandler):
    """Menangani endpoint GET /pesan dan POST /pesan."""

    kotak = KotakPesan()

    def kirim_json(self, status, data):
        isi = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(isi)))
        self.end_headers()
        self.wfile.write(isi)

    def do_GET(self):
        if self.path == "/pesan":
            self.kirim_json(200, {"pesan": self.kotak.semua()})
        else:
            self.kirim_json(404, {"error": "Alamat tidak ditemukan"})

    def do_POST(self):
        if self.path != "/pesan":
            self.kirim_json(404, {"error": "Alamat tidak ditemukan"})
            return

        try:
            panjang = int(self.headers.get("Content-Length", 0))
            data = json.loads(self.rfile.read(panjang))
            self.kotak.tambah(data)
        except (ValueError, KeyError, TypeError):
            self.kirim_json(400, {"error": "Data tidak valid"})
            return

        self.kirim_json(201, {"status": "Pesan diterima"})


def buat_server(host=HOST, port=PORT):
    """Buat instance server (port 0 berarti pilih port bebas)."""
    return ThreadingHTTPServer((host, port), Handler)


def main():
    server = buat_server()
    host, port = server.server_address[:2]
    print(f"Server berjalan di http://{host}:{port} (Ctrl+C untuk berhenti)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer dihentikan.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()

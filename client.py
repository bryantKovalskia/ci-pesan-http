import json
from urllib import request, error

URL = "http://127.0.0.1:8000/pesan"


def panggil(data=None):
    """Tanpa data = GET, dengan data = POST."""
    body = json.dumps(data).encode("utf-8") if data else None
    req = request.Request(URL, data=body, headers={"Content-Type": "application/json"})
    try:
        with request.urlopen(req, timeout=5) as res:
            print(f"[HTTP {res.status} {res.reason}]")
            return json.load(res)
    except error.HTTPError as e:
        print(f"[HTTP {e.code}] {e.read().decode()}")
    except error.URLError:
        print("Gagal terhubung. Pastikan server.py sudah dijalankan.")


def main():
    nama = input("Nama Anda: ").strip() or "Anonim"
    while True:
        print("\n1. Kirim pesan  2. Lihat pesan  3. Keluar")
        pilihan = input("Pilih: ").strip()
        if pilihan == "1":
            hasil = panggil({"nama": nama, "isi": input("Pesan: ")})
            if hasil:
                print(hasil["status"])
        elif pilihan == "2":
            hasil = panggil()
            if hasil:
                for p in hasil["pesan"]:
                    print(f"- {p['nama']}: {p['isi']}")
                if not hasil["pesan"]:
                    print("Belum ada pesan.")
        elif pilihan == "3":
            break
        else:
            print("Pilihan tidak dikenal.")


if __name__ == "__main__":
    main()

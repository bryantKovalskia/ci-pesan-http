# Aplikasi Pesan HTTP — CI dengan GitHub Actions

![Python CI](https://github.com/bryantKovalskia/ci-pesan-http/actions/workflows/ci.yml/badge.svg)

Tugas **Komputasi Awan** — penerapan Continuous Integration (CI) menggunakan
GitHub Actions pada aplikasi client-server pengiriman pesan berbasis HTTP.

## Deskripsi aplikasi

Aplikasi terdiri dari dua bagian:

- **Server** (`src/server.py`) — HTTP server yang menyediakan endpoint
  `GET /pesan` dan `POST /pesan`.
- **Client** (`client.py`) — program terminal untuk mengirim dan melihat pesan.

Logika validasi dan penyimpanan pesan dipisahkan ke `src/pesan.py` agar dapat
diuji secara otomatis tanpa perlu menyalakan server.

## Fitur

- Kirim pesan melalui `POST /pesan` → HTTP `201`.
- Lihat seluruh pesan melalui `GET /pesan` → HTTP `200`.
- Validasi data: nama dan isi tidak boleh kosong → HTTP `400`.
- Alamat tidak dikenal → HTTP `404`.
- Pesan disimpan di memori selama server berjalan.

## Struktur folder

```
ci-pesan-http/
├── .github/workflows/ci.yml   # pipeline CI
├── src/
│   ├── pesan.py               # logika validasi & penyimpanan
│   └── server.py              # HTTP server
├── tests/
│   ├── test_pesan.py          # unit test
│   └── test_server.py         # integration test
├── client.py                  # client terminal
├── pytest.ini
├── requirements.txt
└── README.md
```

## Menjalankan aplikasi

Jalankan server dari folder utama proyek:

```bash
python src/server.py
```

Di terminal lain, jalankan client:

```bash
python client.py
```

Server berjalan di `http://127.0.0.1:8000`.

## Menjalankan pengujian

```bash
pip install pytest
python -m pytest -v
```

Seluruh pengujian juga dijalankan otomatis oleh GitHub Actions setiap kali ada
`push` atau `pull request` ke branch `main`.

## Skenario pengujian

| Fungsi | Skenario | Hasil yang diharapkan |
|---|---|---|
| `validasi` | Data lengkap dan valid | Pesan diterima |
| `validasi` | Nama berisi spasi saja | `DataTidakValid` |
| `validasi` | Field `isi` tidak ada | `DataTidakValid` |
| `validasi` | Data bukan objek JSON | `DataTidakValid` |
| `KotakPesan.tambah` | Kirim 1 pesan | Daftar berisi 1 pesan |
| `KotakPesan.tambah` | Kirim 3 pesan | Urutan pesan terjaga |
| `POST /pesan` | Body JSON valid | HTTP `201` |
| `POST /pesan` | Body tidak valid | HTTP `400` |
| `GET /pesan` | Ada pesan tersimpan | HTTP `200` + daftar pesan |
| `GET /pesan` | Belum ada pesan | HTTP `200` + daftar kosong |
| `GET /salah` | Alamat tidak dikenal | HTTP `404` |

## Pipeline CI

Workflow `.github/workflows/ci.yml` dijalankan otomatis oleh GitHub Actions
pada setiap `push` dan `pull_request` ke branch `main`.

| Tahap | Perintah | Fungsi |
|---|---|---|
| Checkout | `actions/checkout@v6` | Mengambil source code dari repository |
| Setup Python | `actions/setup-python@v6` | Menyiapkan Python 3.12 |
| Install Dependencies | `pip install -r requirements.txt` | Memasang dependensi |
| Build | `python -m compileall src` | Memeriksa sintaks dan mengompilasi bytecode |
| Testing | `pytest tests/ -v` | Menjalankan seluruh pengujian |

## Repository

<https://github.com/bryantKovalskia/ci-pesan-http>

# Aplikasi Pesan HTTP — CI/CD dengan GitHub Actions

![Python CI](https://github.com/bryantKovalskia/ci-pesan-http/actions/workflows/ci.yml/badge.svg)
![Continuous Deployment](https://github.com/bryantKovalskia/ci-pesan-http/actions/workflows/deploy.yml/badge.svg)

**Aplikasi live:** <https://bryantkovalskia.github.io/ci-pesan-http/>

Repository ini berisi dua bagian yang saling melengkapi:

1. **Aplikasi Pesan HTTP (Python)** — server HTTP dan client terminal yang diuji
   otomatis dengan pytest melalui workflow `ci.yml`.
2. **Aplikasi web statis Pesan HTTP** — versi browser dari aplikasi pesan yang
   di-build dan di-deploy otomatis ke GitHub Pages melalui workflow `deploy.yml`
   dengan urutan **Checkout → Build → Testing → Deploy**.

## Aplikasi live

Aplikasi web dapat diakses tanpa instalasi di:

**<https://bryantkovalskia.github.io/ci-pesan-http/>**

Fitur aplikasi web:

- Mengirim pesan melalui formulir (`POST /pesan`) dengan validasi nama dan isi.
- Menampilkan daftar pesan (`GET /pesan`) yang tersimpan di `localStorage`.
- Menampilkan simulasi respons HTTP beserta body JSON (`201`, `200`, `400`, `404`).
- Responsif untuk layar desktop maupun ponsel.

## Pipeline Continuous Integration (CI)

Workflow `.github/workflows/ci.yml` dijalankan pada setiap `push` dan
`pull_request` ke branch `main`.

| Tahap | Perintah | Fungsi |
|---|---|---|
| Checkout | `actions/checkout@v6` | Mengambil source code dari repository |
| Setup Python | `actions/setup-python@v6` | Menyiapkan Python 3.12 |
| Install Dependencies | `pip install -r requirements.txt` + `pytest` | Memasang dependensi |
| Build | `python -m compileall src` | Memeriksa sintaks dan mengompilasi bytecode |
| Testing | `pytest tests/ -v` | Menjalankan seluruh pengujian Python |

## Pipeline Continuous Deployment (CD)

Workflow `.github/workflows/deploy.yml` dijalankan pada setiap `push` ke branch
`main` (dan dapat dijalankan manual lewat `workflow_dispatch`).

```text
Checkout → Build → Testing → Deploy
```

| Tahap | Detail | Fungsi |
|---|---|---|
| Checkout | `actions/checkout@v7` | Mengambil kode repository |
| Setup | `actions/setup-python@v7`, `actions/setup-node@v7` | Menyiapkan Python 3.12 dan Node.js 22 |
| Install Dependencies | `pip install -r requirements.txt pytest` | Memasang dependensi pengujian |
| Build | `python -m compileall -q src scripts` dan `python scripts/build.py` | Memeriksa sintaks Python serta membangun situs statis ke folder `dist/` |
| Testing | `pytest tests/ -v` dan `node --test web/tests/*.test.mjs` | Menjalankan seluruh unit test Python dan JavaScript |
| Upload Artifact | `actions/upload-artifact@v7` | Menyimpan hasil build `dist/` sebagai artifact |
| Deploy | `peaceiris/actions-gh-pages@v4` | Menerbitkan `dist/` ke branch `gh-pages` yang dilayani GitHub Pages |

Job **Deploy** memakai `needs: build-and-test`. Artinya, Deploy hanya berjalan
jika seluruh tahap Checkout, Build, dan Testing berhasil. Bila kompilasi error
atau salah satu test gagal, job Deploy otomatis **skipped** dan situs live tidak
berubah.

### Keamanan kredensial

- Kunci deploy (pasangan kunci SSH ed25519) dibuat khusus untuk repository ini.
- **Public key** didaftarkan sebagai *Deploy Key* dengan akses tulis.
- **Private key** disimpan sebagai *Actions Secret* bernama `DEPLOY_KEY`; nilainya
  tidak pernah ditulis di kode, log, atau repository.
- Konfigurasi non-sensitif (`APP_NAME`, `APP_ENV`, `APP_VERSION`) disimpan
  sebagai *Actions Variables*.
- Tidak ada token API, password, atau private key yang di-commit ke repository.

## Struktur folder

```text
ci-pesan-http/
├── .github/workflows/
│   ├── ci.yml                 # pipeline CI (Python)
│   └── deploy.yml             # pipeline CD (Checkout → Build → Testing → Deploy)
├── src/
│   ├── pesan.py               # logika validasi & KotakPesan (Python)
│   └── server.py              # HTTP server (GET /pesan, POST /pesan)
├── tests/
│   ├── test_pesan.py          # unit test Python
│   ├── test_server.py         # integration test Python
│   └── test_build.py          # pengujian skrip build situs statis
├── web/
│   ├── index.html             # halaman aplikasi web statis
│   ├── styles.css             # tampilan aplikasi
│   ├── app.js                 # interaksi DOM & localStorage
│   ├── logic.js               # validasi & router HTTP tiruan (bisa diuji)
│   ├── favicon.svg
│   ├── package.json
│   └── tests/logic.test.mjs   # unit test JavaScript (node:test)
├── scripts/
│   └── build.py               # build situs ke dist/ (template + aset + manifest)
├── client.py                  # client terminal aplikasi Python
├── pytest.ini
├── requirements.txt
└── README.md
```

## Menjalankan aplikasi Python

Jalankan server dari folder utama proyek:

```bash
python src/server.py
```

Di terminal lain, jalankan client:

```bash
python client.py
```

Server berjalan di `http://127.0.0.1:8000`.

## Menjalankan aplikasi web secara lokal

```bash
python scripts/build.py --source web --output dist
python -m http.server 8080 --directory dist
```

Buka `http://127.0.0.1:8080` di browser.

## Menjalankan pengujian

```bash
pip install pytest
python -m pytest -v
node --test web/tests/*.test.mjs
```

## Skenario pengujian aplikasi Python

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

## Bukti Continuous Deployment

| Kondisi | Commit | Workflow Run | Hasil |
|---|---|---|---|
| Berhasil ter-deploy (awal) | `64d7445` | Run #1 — [52548477600](https://github.com/bryantKovalskia/ci-pesan-http/actions/runs/52548477600) | Checkout, Build, Testing, Deploy **Success**; situs live **v1.0.0** (build #1) dapat diakses |
| Gagal — deployment tertahan | `00bb003` | Run #2 — [52549043012](https://github.com/bryantKovalskia/ci-pesan-http/actions/runs/52549043012) | Build **Success**, Testing **Failure** (unit test JavaScript: 10 lulus, 2 gagal), Upload Artifact & Deploy **Skipped**; situs live tetap **v1.0.0** (commit `64d7445`) |
| Pulih — berhasil ter-deploy kembali | `3197b86` | Run #3 — [52549343703](https://github.com/bryantKovalskia/ci-pesan-http/actions/runs/52549343703) | Checkout, Build, Testing, Deploy **Success**; situs live menampilkan **v1.1.0** (build #3, commit `3197b86`) |

Verifikasi langsung aplikasi live:

- Halaman aplikasi: <https://bryantkovalskia.github.io/ci-pesan-http/>
- Metadata build: <https://bryantkovalskia.github.io/ci-pesan-http/build-info.json>

## Repository

<https://github.com/bryantKovalskia/ci-pesan-http>

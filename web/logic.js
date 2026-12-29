// Logika inti Aplikasi Pesan HTTP versi browser.
// Modul ini bebas dari DOM sehingga dapat diuji langsung dengan Node.js.

export class DataTidakValid extends Error {
  constructor(pesan) {
    super(pesan);
    this.name = "DataTidakValid";
  }
}

/**
 * Meniru fungsi validasi() pada src/pesan.py.
 * Mengembalikan objek { nama, isi } yang sudah dirapikan.
 * @param {unknown} data
 * @returns {{nama: string, isi: string}}
 */
export function validasi(data) {
  if (data === null || typeof data !== "object" || Array.isArray(data)) {
    throw new DataTidakValid("Data pesan tidak valid");
  }
  const nama = typeof data.nama === "string" ? data.nama.trim() : "";
  const isi = typeof data.isi === "string" ? data.isi.trim() : "";

  if (typeof data.nama !== "string") {
    throw new DataTidakValid("Nama tidak boleh kosong");
  }
  if (!isi) {
    throw new DataTidakValid("Isi pesan tidak boleh kosong");
  }
  return { nama, isi };
}

let urutanLokal = 0;

export function buatId() {
  urutanLokal += 1;
  return `pesan-${Date.now().toString(36)}-${urutanLokal}`;
}

/**
 * Membentuk satu pesan siap simpan.
 * @param {unknown} data
 * @param {string} [id]
 * @param {string} [waktu]
 */
export function buatPesan(data, id = buatId(), waktu = new Date().toISOString()) {
  const { nama, isi } = validasi(data);
  return { id, nama, isi, waktu };
}

/** Penyimpanan pesan di memori — dipakai pengujian dan sebagai model UI. */
export class KotakPesan {
  constructor(awal = []) {
    this._pesan = Array.isArray(awal)
      ? awal.filter((p) => p && typeof p === "object")
      : [];
  }

  semua() {
    return this._pesan.map((p) => ({ ...p }));
  }

  jumlah() {
    return this._pesan.length;
  }

  tambah(data) {
    const item = buatPesan(data);
    this._pesan.push(item);
    return { ...item };
  }
}

/**
 * Router HTTP tiruan yang meniru handler src/server.py.
 * Mengembalikan { status, statusText, body, detail? }.
 * @param {string} method
 * @param {string} path
 * @param {unknown} data
 * @param {{semua: () => Array<object>, tambah: (data: unknown) => object}} kotak
 */
export function tanganiRequest(method, path, data, kotak) {
  const metode = String(method || "").toUpperCase();
  const alamat = String(path || "");

  if (metode === "POST" && alamat === "/pesan") {
    try {
      kotak.tambah(data);
      return {
        status: 201,
        statusText: "Created",
        body: { status: "Pesan diterima" },
      };
    } catch (galat) {
      if (galat instanceof DataTidakValid) {
        return {
          status: 400,
          statusText: "Bad Request",
          body: { error: "Data tidak valid" },
          detail: galat.message,
        };
      }
      throw galat;
    }
  }

  if (metode === "GET" && alamat === "/pesan") {
    return {
      status: 200,
      statusText: "OK",
      body: { pesan: kotak.semua() },
    };
  }

  return {
    status: 404,
    statusText: "Not Found",
    body: { error: "Alamat tidak ditemukan" },
  };
}

/** Format waktu ISO menjadi teks Indonesia yang ringkas. */
export function formatWaktu(iso) {
  const tanggal = new Date(iso);
  if (Number.isNaN(tanggal.getTime())) return "-";
  try {
    return new Intl.DateTimeFormat("id-ID", {
      day: "numeric",
      month: "short",
      year: "numeric",
      hour: "2-digit",
      minute: "2-digit",
    }).format(tanggal);
  } catch {
    return tanggal.toISOString().slice(0, 16).replace("T", " ");
  }
}

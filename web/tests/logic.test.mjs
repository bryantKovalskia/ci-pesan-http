import test from "node:test";
import assert from "node:assert/strict";

import {
  DataTidakValid,
  KotakPesan,
  buatPesan,
  formatWaktu,
  tanganiRequest,
  validasi,
} from "../logic.js";

test("validasi: data lengkap dikembalikan dengan rapi", () => {
  assert.deepEqual(validasi({ nama: "Budi", isi: "Halo" }), {
    nama: "Budi",
    isi: "Halo",
  });
});

test("validasi: spasi berlebih di awal dan akhir dirapikan", () => {
  assert.deepEqual(validasi({ nama: "  Budi  ", isi: "  Halo  " }), {
    nama: "Budi",
    isi: "Halo",
  });
});

test("validasi: nama kosong ditolak", () => {
  assert.throws(() => validasi({ nama: "", isi: "Halo" }), DataTidakValid);
});

test("validasi: nama berisi spasi saja ditolak", () => {
  assert.throws(
    () => validasi({ nama: "   ", isi: "Halo" }),
    /Nama tidak boleh kosong/,
  );
});

test("validasi: field isi yang tidak ada ditolak", () => {
  assert.throws(() => validasi({ nama: "Budi" }), /Isi pesan tidak boleh kosong/);
});

test("validasi: data bukan objek ditolak", () => {
  for (const data of [null, ["Budi", "Halo"], "Budi", 42]) {
    assert.throws(() => validasi(data), DataTidakValid);
  }
});

test("POST /pesan valid menghasilkan 201 dan menyimpan pesan", () => {
  const kotak = new KotakPesan();
  const res = tanganiRequest("POST", "/pesan", { nama: "Budi", isi: "Halo" }, kotak);

  assert.equal(res.status, 201);
  assert.equal(res.statusText, "Created");
  assert.deepEqual(res.body, { status: "Pesan diterima" });
  assert.equal(kotak.jumlah(), 1);
  assert.equal(kotak.semua()[0].nama, "Budi");
  assert.equal(kotak.semua()[0].isi, "Halo");
});

test("POST /pesan tidak valid menghasilkan 400 dan tidak menyimpan", () => {
  const kotak = new KotakPesan();
  const res = tanganiRequest("POST", "/pesan", { nama: "Budi" }, kotak);

  assert.equal(res.status, 400);
  assert.equal(res.statusText, "Bad Request");
  assert.deepEqual(res.body, { error: "Data tidak valid" });
  assert.match(res.detail, /Isi pesan/);
  assert.equal(kotak.jumlah(), 0);
});

test("GET /pesan mengembalikan daftar pesan yang tersimpan", () => {
  const kotak = new KotakPesan();
  kotak.tambah({ nama: "Budi", isi: "Halo" });
  const res = tanganiRequest("GET", "/pesan", undefined, kotak);

  assert.equal(res.status, 200);
  assert.equal(res.body.pesan.length, 1);
  assert.equal(res.body.pesan[0].nama, "Budi");
  assert.equal(res.body.pesan[0].isi, "Halo");
});

test("GET /pesan saat kosong mengembalikan array kosong", () => {
  const res = tanganiRequest("GET", "/pesan", undefined, new KotakPesan());
  assert.equal(res.status, 200);
  assert.deepEqual(res.body, { pesan: [] });
});

test("alamat tidak dikenal mengembalikan 404", () => {
  const res = tanganiRequest("GET", "/salah", undefined, new KotakPesan());
  assert.equal(res.status, 404);
  assert.deepEqual(res.body, { error: "Alamat tidak ditemukan" });
});

test("KotakPesan.semua mengembalikan salinan dan buatPesan merapikan data", () => {
  const kotak = new KotakPesan();
  kotak.tambah({ nama: "  Budi  ", isi: "  Halo  " });
  const daftar = kotak.semua();
  daftar[0].isi = "diubah dari luar";

  assert.equal(kotak.semua()[0].isi, "Halo");
  assert.match(kotak.semua()[0].id, /^pesan-/);
  assert.ok(formatWaktu(kotak.semua()[0].waktu).length > 0);

  const baru = buatPesan({ nama: "Siti", isi: "Pagi" }, "pesan-1", "2026-12-29T01:00:00.000Z");
  assert.deepEqual(baru, {
    id: "pesan-1",
    nama: "Siti",
    isi: "Pagi",
    waktu: "2026-12-29T01:00:00.000Z",
  });
});

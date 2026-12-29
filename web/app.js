import { KotakPesan, formatWaktu, tanganiRequest } from "./logic.js";

const STORAGE_KEY = "pesan-http-v1";

const form = document.getElementById("form-pesan");
const inputNama = document.getElementById("nama");
const inputIsi = document.getElementById("isi");
const fieldNama = document.getElementById("field-nama");
const fieldIsi = document.getElementById("field-isi");
const errorNama = document.getElementById("nama-error");
const errorIsi = document.getElementById("isi-error");
const counter = document.getElementById("counter");
const btnKirim = document.getElementById("btn-kirim");
const btnRefresh = document.getElementById("btn-refresh");
const daftar = document.getElementById("daftar");
const kosong = document.getElementById("kosong");
const jumlahPesan = document.getElementById("jumlah-pesan");
const statusPill = document.getElementById("status-pill");
const respMethod = document.getElementById("resp-method");
const respPath = document.getElementById("resp-path");
const respTime = document.getElementById("resp-time");
const respBody = document.getElementById("resp-body");
const respNote = document.getElementById("resp-note");

function bacaPenyimpanan() {
  try {
    const mentah = window.localStorage.getItem(STORAGE_KEY);
    if (!mentah) return [];
    const data = JSON.parse(mentah);
    return Array.isArray(data) ? data : [];
  } catch {
    return [];
  }
}

function simpanPenyimpanan() {
  try {
    window.localStorage.setItem(STORAGE_KEY, JSON.stringify(kotak.semua()));
    return true;
  } catch {
    return false;
  }
}

const kotak = new KotakPesan(bacaPenyimpanan());

function jamSekarang() {
  try {
    return new Intl.DateTimeFormat("id-ID", {
      hour: "2-digit",
      minute: "2-digit",
      second: "2-digit",
    }).format(new Date());
  } catch {
    return new Date().toISOString().slice(11, 19);
  }
}

function kelasStatus(status) {
  if (status === 201 || status === 200) return "status-success";
  if (status === 400 || status === 404) return "status-error";
  return "status-info";
}

function kelasCatatan(status) {
  if (status === 201 || status === 200) return "note-success";
  if (status === 400 || status === 404) return "note-error";
  return "note-info";
}

function catatanRespons(res) {
  if (res.status === 201) {
    return "Pesan valid — tersimpan di browser ini dan langsung tampil pada daftar pesan.";
  }
  if (res.status === 200) {
    const total = res.body?.pesan?.length ?? 0;
    return `Daftar pesan berhasil dimuat (${total} pesan). Data berasal dari localStorage browser.`;
  }
  if (res.status === 400) {
    return `Validasi gagal: ${res.detail || "data tidak valid"}. Pesan tidak disimpan.`;
  }
  if (res.status === 404) {
    return "Alamat tidak ditemukan. Coba endpoint POST /pesan atau GET /pesan.";
  }
  return "Respons diterima.";
}

function tampilkanRespons(res, method, path) {
  statusPill.textContent = `${res.status} ${res.statusText}`;
  statusPill.className = `status-pill ${kelasStatus(res.status)}`;
  respMethod.textContent = method;
  respMethod.className = `method-pill ${method === "GET" ? "method-get" : "method-post"}`;
  respPath.textContent = path;
  respTime.textContent = jamSekarang();
  respBody.textContent = JSON.stringify(res.body, null, 2);
  respNote.textContent = catatanRespons(res);
  respNote.className = `response-note ${kelasCatatan(res.status)}`;
}

function bersihkanError() {
  fieldNama.classList.remove("has-error");
  fieldIsi.classList.remove("has-error");
  errorNama.textContent = "";
  errorIsi.textContent = "";
  inputNama.removeAttribute("aria-invalid");
  inputIsi.removeAttribute("aria-invalid");
}

function tampilkanErrorValidasi(detail) {
  const pesan = String(detail || "Data tidak valid");
  if (pesan.toLowerCase().includes("nama")) {
    errorNama.textContent = pesan;
    fieldNama.classList.add("has-error");
    inputNama.setAttribute("aria-invalid", "true");
    inputNama.focus();
  } else if (pesan.toLowerCase().includes("isi")) {
    errorIsi.textContent = pesan;
    fieldIsi.classList.add("has-error");
    inputIsi.setAttribute("aria-invalid", "true");
    inputIsi.focus();
  }
}

function inisial(nama) {
  const teks = String(nama || "").trim();
  if (!teks) return "?";
  return Array.from(teks)[0].toUpperCase();
}

function buatKartuPesan(pesan, nomor) {
  const article = document.createElement("article");
  article.className = "message";

  const avatar = document.createElement("span");
  avatar.className = "avatar";
  avatar.setAttribute("aria-hidden", "true");
  avatar.textContent = inisial(pesan.nama);

  const utama = document.createElement("div");
  utama.className = "message-main";

  const meta = document.createElement("div");
  meta.className = "message-meta";

  const nama = document.createElement("strong");
  nama.className = "message-name";
  nama.textContent = pesan.nama;

  const waktu = document.createElement("time");
  waktu.className = "message-time";
  waktu.dateTime = pesan.waktu || "";
  waktu.textContent = formatWaktu(pesan.waktu);

  const isi = document.createElement("p");
  isi.className = "message-text";
  isi.textContent = pesan.isi;

  meta.append(nama, waktu);
  utama.append(meta, isi);

  const indeks = document.createElement("span");
  indeks.className = "message-index";
  indeks.setAttribute("aria-hidden", "true");
  indeks.textContent = `#${String(nomor).padStart(2, "0")}`;

  article.append(avatar, utama, indeks);
  return article;
}

function renderDaftarPesan() {
  const semua = kotak.semua();
  jumlahPesan.textContent = String(semua.length);
  daftar.replaceChildren();

  if (semua.length === 0) {
    kosong.hidden = false;
    return;
  }

  kosong.hidden = true;
  const fragmen = document.createDocumentFragment();
  semua
    .map((pesan, i) => ({ pesan, nomor: i + 1 }))
    .reverse()
    .forEach(({ pesan, nomor }) => fragmen.appendChild(buatKartuPesan(pesan, nomor)));
  daftar.appendChild(fragmen);
}

function perbaruiCounter() {
  const panjang = inputIsi.value.length;
  counter.textContent = `${panjang} / ${inputIsi.maxLength}`;
  counter.classList.toggle("is-near", panjang >= inputIsi.maxLength - 30);
}

inputIsi.addEventListener("input", () => {
  perbaruiCounter();
  if (fieldIsi.classList.contains("has-error")) {
    fieldIsi.classList.remove("has-error");
    errorIsi.textContent = "";
    inputIsi.removeAttribute("aria-invalid");
  }
});

inputNama.addEventListener("input", () => {
  if (fieldNama.classList.contains("has-error")) {
    fieldNama.classList.remove("has-error");
    errorNama.textContent = "";
    inputNama.removeAttribute("aria-invalid");
  }
});

form.addEventListener("submit", (event) => {
  event.preventDefault();
  bersihkanError();

  const data = { nama: inputNama.value, isi: inputIsi.value };
  btnKirim.disabled = true;
  let res;
  try {
    res = tanganiRequest("POST", "/pesan", data, kotak);
  } finally {
    btnKirim.disabled = false;
  }

  tampilkanRespons(res, "POST", "/pesan");

  if (res.status === 201) {
    simpanPenyimpanan();
    renderDaftarPesan();
    form.reset();
    perbaruiCounter();
    inputNama.focus();
  } else if (res.status === 400) {
    tampilkanErrorValidasi(res.detail);
  }
});

form.addEventListener("reset", () => {
  bersihkanError();
  window.setTimeout(perbaruiCounter, 0);
});

btnRefresh.addEventListener("click", () => {
  const res = tanganiRequest("GET", "/pesan", undefined, kotak);
  renderDaftarPesan();
  tampilkanRespons(res, "GET", "/pesan");
});

// Tampilan awal: muat daftar pesan dan tampilkan respons GET /pesan.
renderDaftarPesan();
perbaruiCounter();
const awal = tanganiRequest("GET", "/pesan", undefined, kotak);
tampilkanRespons(awal, "GET", "/pesan");

"""Unit test untuk logika aplikasi pesan (src/pesan.py)."""
import pytest

from pesan import DataTidakValid, KotakPesan, validasi


@pytest.fixture()
def kotak():
    return KotakPesan()


def test_validasi_data_lengkap():
    hasil = validasi({"nama": "Budi", "isi": "Halo"})
    assert hasil == {"nama": "Budi", "isi": "Halo"}


def test_validasi_merapikan_spasi():
    hasil = validasi({"nama": "  Budi  ", "isi": "  Halo  "})
    assert hasil == {"nama": "Budi", "isi": "Halo"}


def test_validasi_nama_kosong_ditolak():
    with pytest.raises(DataTidakValid):
        validasi({"nama": "   ", "isi": "Halo"})


def test_validasi_isi_tidak_ada_ditolak():
    with pytest.raises(DataTidakValid):
        validasi({"nama": "Budi"})


def test_validasi_bukan_objek_ditolak():
    with pytest.raises(DataTidakValid):
        validasi(["Budi", "Halo"])


def test_tambah_satu_pesan(kotak):
    kotak.tambah({"nama": "Budi", "isi": "Halo"})
    assert kotak.jumlah() == 1
    assert kotak.semua() == [{"nama": "Budi", "isi": "Halo"}]


def test_tambah_tiga_pesan_urutan_terjaga(kotak):
    for i in range(1, 4):
        kotak.tambah({"nama": f"User{i}", "isi": f"Pesan {i}"})

    assert kotak.jumlah() == 3
    assert [p["isi"] for p in kotak.semua()] == ["Pesan 1", "Pesan 2", "Pesan 3"]


def test_semua_mengembalikan_salinan(kotak):
    kotak.tambah({"nama": "Budi", "isi": "Halo"})

    hasil = kotak.semua()
    hasil.append({"nama": "Palsu", "isi": "Tidak boleh masuk"})

    assert kotak.jumlah() == 1

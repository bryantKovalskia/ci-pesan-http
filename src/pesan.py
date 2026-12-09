"""Logika inti aplikasi pesan.

Modul ini tidak bergantung pada HTTP sehingga dapat diuji secara otomatis
tanpa perlu menyalakan server.
"""


class DataTidakValid(ValueError):
    """Dilempar ketika data pesan tidak memenuhi aturan validasi."""


def validasi(data):
    """Validasi dan bersihkan satu payload pesan.

    Args:
        data: objek hasil decode JSON.

    Returns:
        dict dengan kunci ``nama`` dan ``isi`` yang sudah dirapikan.

    Raises:
        DataTidakValid: jika data bukan objek atau nama/isi kosong.
    """
    if not isinstance(data, dict):
        raise DataTidakValid("Data harus berupa objek JSON")

    nama = str(data.get("nama", "")).strip()
    isi = str(data.get("isi", "")).strip()

    if not nama:
        raise DataTidakValid("Nama tidak boleh kosong")
    if not isi:
        raise DataTidakValid("Isi pesan tidak boleh kosong")

    return {"nama": nama, "isi": isi}


class KotakPesan:
    """Menyimpan daftar pesan di memori selama server berjalan."""

    def __init__(self):
        self._pesan = []

    def tambah(self, data):
        """Validasi lalu simpan satu pesan baru."""
        pesan = validasi(data)
        self._pesan.append(pesan)
        return pesan

    def semua(self):
        """Kembalikan salinan daftar pesan."""
        return list(self._pesan)

    def jumlah(self):
        """Kembalikan banyaknya pesan yang tersimpan."""
        return len(self._pesan)

    def kosongkan(self):
        """Hapus semua pesan (dipakai saat pengujian)."""
        self._pesan.clear()

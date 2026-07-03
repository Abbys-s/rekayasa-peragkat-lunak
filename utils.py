"""
utils.py
--------
Fungsi bantu kecil yang dipakai oleh main.py:
- Format tanggal & hari dalam Bahasa Indonesia (tanpa bergantung pada
  locale sistem, karena locale "id_ID" belum tentu terpasang di
  komputer pengguna).
- Resolusi warna CTk (light/dark tuple) menjadi satu warna konkret,
  dipakai saat menggambar logo di atas tkinter.Canvas biasa.
"""

from datetime import datetime

HARI_ID = {
    0: "Senin", 1: "Selasa", 2: "Rabu", 3: "Kamis",
    4: "Jumat", 5: "Sabtu", 6: "Minggu",
}

BULAN_ID = {
    1: "Januari", 2: "Februari", 3: "Maret", 4: "April",
    5: "Mei", 6: "Juni", 7: "Juli", 8: "Agustus",
    9: "September", 10: "Oktober", 11: "November", 12: "Desember",
}


def format_tanggal_lengkap(dt: datetime) -> str:
    """Contoh: 'Selasa, 30 Juni 2026'."""
    return f"{HARI_ID[dt.weekday()]}, {dt.day} {BULAN_ID[dt.month]} {dt.year}"


def format_tanggal_singkat(tanggal_str: str) -> str:
    """Mengubah '2026-06-30' (format csv) menjadi '30 Jun 2026'."""
    try:
        d = datetime.strptime(tanggal_str, "%Y-%m-%d")
        return f"{d.day} {BULAN_ID[d.month][:3]} {d.year}"
    except ValueError:
        return tanggal_str


def resolve_color(color, mode_gelap: bool):
    """
    CTk sering memakai warna berupa tuple (warna_terang, warna_gelap).
    Fungsi ini mengembalikan satu warna konkret sesuai mode saat ini,
    dipakai untuk widget tkinter biasa (mis. Canvas) yang tidak
    mendukung tuple warna secara langsung.
    """
    if isinstance(color, (tuple, list)):
        return color[1] if mode_gelap else color[0]
    return color
"""
database.py
-----------
Lapisan data untuk aplikasi Absensi Mahasiswa.
Semua penyimpanan menggunakan file CSV (tanpa database server),
sesuai dengan rancangan: "Login Mahasiswa/daftar menggunakan NIM
sehingga database menggunakan csv".

Tiga file CSV yang dikelola:
- mahasiswa.csv  -> akun mahasiswa (nim, nama, password)
- matakuliah.csv -> daftar mata kuliah yang bisa diabsen
- absensi.csv    -> catatan kehadiran (riwayat)
"""

import csv
import os
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")

MAHASISWA_FILE = os.path.join(DATA_DIR, "mahasiswa.csv")
MATAKULIAH_FILE = os.path.join(DATA_DIR, "matakuliah.csv")
ABSENSI_FILE = os.path.join(DATA_DIR, "absensi.csv")

# Data mata kuliah awal supaya aplikasi langsung bisa dicoba
MATAKULIAH_AWAL = [
    ["MK001", "Pemrograman Python", "Dr. Andi Wijaya, M.Kom", "Senin", "08:00 - 10:00"],
    ["MK002", "Basis Data", "Siti Rahayu, M.T", "Selasa", "10:00 - 12:00"],
    ["MK003", "Struktur Data", "Budi Hartono, M.Kom", "Rabu", "13:00 - 15:00"],
    ["MK004", "Jaringan Komputer", "Citra Dewi, M.T", "Kamis", "08:00 - 10:00"],
    ["MK005", "Kecerdasan Buatan", "Dr. Eko Prasetyo", "Jumat", "10:00 - 12:00"],
    ["MK006", "Rekayasa Perangkat Lunak", "Hendra Gunawan, M.T", "Senin", "13:00 - 15:00"],
]

# Akun contoh agar aplikasi bisa langsung dicoba tanpa daftar dulu
MAHASISWA_AWAL = [
    ["2024001", "Mahasiswa Demo", "demo123"],
]


def _buat_file_jika_belum_ada(path, header, data_awal=None):
    if not os.path.exists(path):
        with open(path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(header)
            if data_awal:
                writer.writerows(data_awal)


def init_database():
    """Memastikan folder data dan ketiga file csv tersedia sebelum aplikasi dipakai."""
    os.makedirs(DATA_DIR, exist_ok=True)
    _buat_file_jika_belum_ada(MAHASISWA_FILE, ["nim", "nama", "password"], MAHASISWA_AWAL)
    _buat_file_jika_belum_ada(MATAKULIAH_FILE, ["kode_mk", "nama_mk", "dosen", "hari", "jam"], MATAKULIAH_AWAL)
    _buat_file_jika_belum_ada(ABSENSI_FILE, ["nim", "kode_mk", "nama_mk", "tanggal", "waktu", "status"])


def _baca_csv(path):
    with open(path, "r", newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


# ---------------------------------------------------------------------------
# MAHASISWA (Login & Registrasi)
# ---------------------------------------------------------------------------

def cari_mahasiswa(nim):
    """Mencari satu baris mahasiswa berdasarkan NIM. Mengembalikan dict atau None."""
    for row in _baca_csv(MAHASISWA_FILE):
        if row["nim"] == nim:
            return row
    return None


def daftar_mahasiswa(nim, nama, password):
    """
    Mendaftarkan mahasiswa baru ke mahasiswa.csv.
    Mengembalikan tuple (berhasil: bool, pesan: str).
    """
    nim = nim.strip()
    nama = nama.strip()

    if not nim or not nama or not password:
        return False, "Semua kolom wajib diisi."
    if not nim.isalnum():
        return False, "NIM hanya boleh berisi huruf dan angka."
    if len(password) < 4:
        return False, "Password minimal 4 karakter."
    if cari_mahasiswa(nim):
        return False, "NIM sudah terdaftar. Silakan masuk."

    with open(MAHASISWA_FILE, "a", newline="", encoding="utf-8") as f:
        csv.writer(f).writerow([nim, nama, password])
    return True, "Pendaftaran berhasil."


def validasi_login(nim, password):
    """
    Validasi NIM + password terhadap mahasiswa.csv.
    Mengembalikan data mahasiswa (dict) jika cocok, None jika tidak ('Login Ulang').
    """
    mhs = cari_mahasiswa(nim.strip())
    if mhs and mhs["password"] == password:
        return mhs
    return None


# ---------------------------------------------------------------------------
# MATA KULIAH
# ---------------------------------------------------------------------------

def daftar_matakuliah():
    """Mengembalikan seluruh daftar mata kuliah yang tersedia untuk diabsen."""
    return _baca_csv(MATAKULIAH_FILE)


# ---------------------------------------------------------------------------
# ABSENSI
# ---------------------------------------------------------------------------

def sudah_absen_hari_ini(nim, kode_mk):
    """Cek apakah mahasiswa sudah absen mata kuliah ini pada tanggal hari ini."""
    hari_ini = datetime.now().strftime("%Y-%m-%d")
    for row in _baca_csv(ABSENSI_FILE):
        if row["nim"] == nim and row["kode_mk"] == kode_mk and row["tanggal"] == hari_ini:
            return True
    return False


def simpan_absensi(nim, kode_mk, nama_mk):
    """Menyimpan satu baris absensi baru (status Hadir) dengan tanggal & waktu saat ini."""
    now = datetime.now()
    with open(ABSENSI_FILE, "a", newline="", encoding="utf-8") as f:
        csv.writer(f).writerow([
            nim,
            kode_mk,
            nama_mk,
            now.strftime("%Y-%m-%d"),
            now.strftime("%H:%M:%S"),
            "Hadir",
        ])


def riwayat_absensi(nim):
    """Mengembalikan seluruh riwayat absensi milik satu NIM, terbaru di atas."""
    data = [row for row in _baca_csv(ABSENSI_FILE) if row["nim"] == nim]
    data.sort(key=lambda r: (r["tanggal"], r["waktu"]), reverse=True)
    return data
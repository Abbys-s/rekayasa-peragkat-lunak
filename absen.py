"""
main.py
-------
Aplikasi Absensi Mahasiswa — GUI modern dengan CustomTkinter.

Alur mengikuti flowchart:
Mulai -> Login/Daftar (NIM, csv) -> Validasi Login?
  -> Tidak -> Login Ulang
  -> Ya -> Menu Absensi -> Pilih Mata Kuliah -> pilih opsi absen
       -> sudah absen? Ya -> tampilkan pesan (dari csv)
       -> sudah absen? Tidak -> simpan data -> tampilkan status berhasil
       -> Lihat Riwayat & Logout -> Selesai

Catatan: "Lihat Riwayat" dan "Logout" dibuat sebagai menu yang selalu
bisa diakses dari sidebar (bukan urutan paksa satu arah), supaya
aplikasi terasa wajar dipakai sebagai GUI sungguhan.

Jalankan dengan:  python main.py
"""

import tkinter as tk
import customtkinter as ctk
from datetime import datetime

import database as db
import utils

# ============================================================
# KONFIGURASI TAMPILAN
# ============================================================

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# Warna tetap untuk sidebar & panel brand (identitas kampus: navy + emas),
# sengaja TIDAK ikut berubah saat mode terang/gelap supaya identitas brand konsisten.
NAVY_DARK = "#10182C"
NAVY = "#192748"
NAVY_LIGHT = "#2B3F6E"
GOLD = "#D4A94B"
GOLD_HOVER = "#C2983D"
CREAM_TEXT = "#F2EFE6"
MUTED_NAVY_TEXT = "#94A3C4"

# Warna adaptif (terang, gelap) untuk area konten utama
BG = ("#F5F3EE", "#0D111B")
CARD = ("#FFFFFF", "#171C2B")
CARD_SOFT = ("#EFECE3", "#1F2538")
TEXT_PRIMARY = ("#1A1A2E", "#F0EFE9")
TEXT_MUTED = ("#6B6B7B", "#8B92AB")
BORDER = ("#E5E2D6", "#262C40")

SUCCESS = "#2F8558"
SUCCESS_BG = ("#E3F3EA", "#142A1E")
ERROR = "#B23A48"
ERROR_BG = ("#FBE7E9", "#2D161A")
WARNING = "#B9772E"
WARNING_BG = ("#FBF0E1", "#2D2412")


def font(size, weight="normal"):
    return ctk.CTkFont(size=size, weight=weight)


# ============================================================
# LOGO — digambar manual di Canvas (lingkaran emas + centang navy),
# melambangkan "kehadiran terkonfirmasi" alih-alih ikon generik.
# ============================================================

def buat_logo(parent, latar, size=52):
    canvas = tk.Canvas(parent, width=size, height=size, bg=latar, highlightthickness=0)
    pad = size * 0.06
    canvas.create_oval(pad, pad, size - pad, size - pad, fill=GOLD, outline="")
    tebal = max(3, int(size * 0.08))
    canvas.create_line(size * 0.27, size * 0.53, size * 0.43, size * 0.70,
                        fill=NAVY_DARK, width=tebal, capstyle="round")
    canvas.create_line(size * 0.43, size * 0.70, size * 0.76, size * 0.31,
                        fill=NAVY_DARK, width=tebal, capstyle="round")
    return canvas


# ============================================================
# APLIKASI UTAMA — mengatur perpindahan antar halaman
# ============================================================

class AbsensiApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("SiAbsen — Sistem Absensi Mahasiswa")
        self.geometry("1080x680")
        self.minsize(960, 620)

        db.init_database()
        self.current_user = None

        self.container = ctk.CTkFrame(self, fg_color=BG, corner_radius=0)
        self.container.pack(fill="both", expand=True)

        self.tampilkan_login()

    def _bersihkan_container(self):
        for w in self.container.winfo_children():
            w.destroy()

    def tampilkan_login(self):
        self.current_user = None
        self._bersihkan_container()
        HalamanLogin(self.container, self)

    def tampilkan_dashboard(self, halaman="absensi"):
        self._bersihkan_container()
        Dashboard(self.container, self, halaman)


# ============================================================
# HALAMAN LOGIN / DAFTAR
# ============================================================

class HalamanLogin(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color=BG, corner_radius=0)
        self.app = app
        self.pack(fill="both", expand=True)

        self.grid_columnconfigure(0, weight=4, uniform="kolom")
        self.grid_columnconfigure(1, weight=5, uniform="kolom")
        self.grid_rowconfigure(0, weight=1)

        self._panel_brand()
        self._panel_form()

    # -- panel kiri: identitas aplikasi, warna tetap navy + emas --
    def _panel_brand(self):
        panel = tk.Frame(self, bg=NAVY)
        panel.grid(row=0, column=0, sticky="nsew")

        wrapper = tk.Frame(panel, bg=NAVY)
        wrapper.place(relx=0.5, rely=0.5, anchor="center")

        buat_logo(wrapper, NAVY, size=64).pack(pady=(0, 18))

        tk.Label(wrapper, text="SiAbsen", font=("Helvetica", 30, "bold"),
                 fg=CREAM_TEXT, bg=NAVY).pack()
        tk.Label(wrapper, text="Sistem Absensi Mahasiswa Berbasis NIM",
                 font=("Helvetica", 13), fg=MUTED_NAVY_TEXT, bg=NAVY).pack(pady=(6, 28))

        for teks in ("Absen per mata kuliah",
                     "Riwayat kehadiran Mahasiswa",
                     "Universitas Muhammadiyah Cirebon"):
            baris = tk.Frame(wrapper, bg=NAVY)
            baris.pack(anchor="w", pady=4, fill="x")
            tk.Label(baris, text="●", font=("Helvetica", 8), fg=GOLD, bg=NAVY).pack(side="left", padx=(0, 8))
            tk.Label(baris, text=teks, font=("Helvetica", 12), fg=CREAM_TEXT, bg=NAVY, anchor="w").pack(side="left")

    # -- panel kanan: form login / daftar --
    def _panel_form(self):
        panel = ctk.CTkFrame(self, fg_color=BG, corner_radius=0)
        panel.grid(row=0, column=1, sticky="nsew")
        panel.grid_rowconfigure(0, weight=1)
        panel.grid_rowconfigure(2, weight=1)
        panel.grid_columnconfigure(0, weight=1)

        card = ctk.CTkFrame(panel, fg_color=CARD, corner_radius=18, width=380)
        card.grid(row=1, column=0)
        card.grid_propagate(False)

        ctk.CTkLabel(card, text="Selamat Datang", font=font(21, "bold"),
                     text_color=TEXT_PRIMARY).pack(pady=(32, 2), padx=40)
        ctk.CTkLabel(card, text="Masuk dengan NIM atau daftar akun baru",
                     font=font(12), text_color=TEXT_MUTED).pack(pady=(0, 18), padx=40)

        tabs = ctk.CTkTabview(
            card, width=300, fg_color="transparent",
            segmented_button_fg_color=CARD_SOFT,
            segmented_button_selected_color=GOLD,
            segmented_button_selected_hover_color=GOLD_HOVER,
            segmented_button_unselected_hover_color=CARD_SOFT,
            text_color=NAVY_DARK,
        )
        tabs.pack(padx=32, pady=(0, 30), fill="both", expand=True)
        tabs.add("Masuk")
        tabs.add("Daftar")

        self._tab_masuk(tabs.tab("Masuk"))
        self._tab_daftar(tabs.tab("Daftar"))

    @staticmethod
    def _label(master, text):
        ctk.CTkLabel(master, text=text, font=font(12), text_color=TEXT_MUTED, anchor="w").pack(fill="x", pady=(12, 4))

    # ---------------- TAB MASUK ----------------
    def _tab_masuk(self, tab):
        self._label(tab, "NIM")
        self.in_nim = ctk.CTkEntry(tab, placeholder_text="Masukkan NIM", height=38, corner_radius=8)
        self.in_nim.pack(fill="x")

        self._label(tab, "Password")
        self.in_pass = ctk.CTkEntry(tab, placeholder_text="Masukkan password", show="•", height=38, corner_radius=8)
        self.in_pass.pack(fill="x")
        self.in_pass.bind("<Return>", lambda e: self._proses_login())

        self.lbl_status_masuk = ctk.CTkLabel(tab, text="", font=font(11, "bold"), anchor="w", wraplength=280)
        self.lbl_status_masuk.pack(fill="x", pady=(8, 0))

        ctk.CTkButton(tab, text="Masuk", height=42, corner_radius=8, font=font(13, "bold"),
                      fg_color=GOLD, hover_color=GOLD_HOVER, text_color=NAVY_DARK,
                      command=self._proses_login).pack(fill="x", pady=(14, 6))

        ctk.CTkLabel(tab, text="Akun demo — NIM: 2024001, password: demo123",
                     font=font(10), text_color=TEXT_MUTED).pack(pady=(4, 0))

    def _proses_login(self):
        nim = self.in_nim.get().strip()
        pw = self.in_pass.get()
        if not nim or not pw:
            self.lbl_status_masuk.configure(text="NIM dan password wajib diisi.", text_color=ERROR)
            return
        user = db.validasi_login(nim, pw)
        if user:
            self.app.current_user = user
            self.app.tampilkan_dashboard()
        else:
            # Validasi Login = Tidak -> tetap di halaman ini (Login Ulang)
            self.lbl_status_masuk.configure(text="NIM atau password salah. Silakan coba lagi.", text_color=ERROR)

    # ---------------- TAB DAFTAR ----------------
    def _tab_daftar(self, tab):
        self._label(tab, "NIM")
        self.r_nim = ctk.CTkEntry(tab, placeholder_text="Contoh: 2024010", height=35, corner_radius=8)
        self.r_nim.pack(fill="x")

        self._label(tab, "Nama Lengkap")
        self.r_nama = ctk.CTkEntry(tab, placeholder_text="Nama sesuai KTM", height=35, corner_radius=8)
        self.r_nama.pack(fill="x")

        self._label(tab, "Password")
        self.r_pass = ctk.CTkEntry(tab, placeholder_text="Minimal 4 karakter", show="•", height=35, corner_radius=8)
        self.r_pass.pack(fill="x")

        self._label(tab, "Konfirmasi Password")
        self.r_pass2 = ctk.CTkEntry(tab, placeholder_text="Ulangi password", show="•", height=35, corner_radius=8)
        self.r_pass2.pack(fill="x")
        self.r_pass2.bind("<Return>", lambda e: self._proses_daftar())

        self.lbl_status_daftar = ctk.CTkLabel(tab, text="", font=font(11, "bold"), anchor="w", wraplength=280)
        self.lbl_status_daftar.pack(fill="x", pady=(8, 0))

        ctk.CTkButton(tab, text="Daftar", height=40, corner_radius=8, font=font(13, "bold"),
                      fg_color=NAVY, hover_color=NAVY_LIGHT,
                      command=self._proses_daftar).pack(fill="x", pady=(12, 0))

    def _proses_daftar(self):
        nim = self.r_nim.get()
        nama = self.r_nama.get()
        pw = self.r_pass.get()
        pw2 = self.r_pass2.get()

        if pw != pw2:
            self.lbl_status_daftar.configure(text="Konfirmasi password tidak cocok.", text_color=ERROR)
            return

        berhasil, pesan = db.daftar_mahasiswa(nim, nama, pw)
        if berhasil:
            self.lbl_status_daftar.configure(
                text=f"Akun {nama.strip()} berhasil dibuat. Silakan masuk lewat tab Masuk.",
                text_color=SUCCESS,
            )
            self.r_nim.delete(0, "end")
            self.r_nama.delete(0, "end")
            self.r_pass.delete(0, "end")
            self.r_pass2.delete(0, "end")
        else:
            self.lbl_status_daftar.configure(text=pesan, text_color=ERROR)


# ============================================================
# DASHBOARD — sidebar tetap (navy) + konten berganti
# ============================================================

class Dashboard(ctk.CTkFrame):
    def __init__(self, master, app, halaman_aktif="absensi"):
        super().__init__(master, fg_color=BG, corner_radius=0)
        self.app = app
        self.pack(fill="both", expand=True)

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.tombol_nav = {}
        self._buat_sidebar()

        self.area_konten = ctk.CTkFrame(self, fg_color=BG, corner_radius=0)
        self.area_konten.grid(row=0, column=1, sticky="nsew")

        self._set_halaman_aktif(halaman_aktif)

    # ---------------- SIDEBAR ----------------
    def _buat_sidebar(self):
        sidebar = tk.Frame(self, bg=NAVY, width=232)
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_propagate(False)

        header = tk.Frame(sidebar, bg=NAVY)
        header.pack(fill="x", padx=22, pady=(26, 22))
        buat_logo(header, NAVY, size=36).pack(side="left", padx=(0, 10))
        tk.Label(header, text="SiAbsen", font=("Helvetica", 17, "bold"), fg=CREAM_TEXT, bg=NAVY).pack(side="left")

        nama = self.app.current_user["nama"]
        nim = self.app.current_user["nim"]
        kartu_user = tk.Frame(sidebar, bg=NAVY_LIGHT)
        kartu_user.pack(fill="x", padx=18, pady=(0, 22))
        tk.Label(kartu_user, text=nama, font=("Helvetica", 13, "bold"), fg=CREAM_TEXT, bg=NAVY_LIGHT,
                 anchor="w", justify="left", wraplength=170).pack(fill="x", padx=14, pady=(12, 0))
        tk.Label(kartu_user, text=f"NIM {nim}", font=("Helvetica", 11), fg=MUTED_NAVY_TEXT, bg=NAVY_LIGHT,
                 anchor="w").pack(fill="x", padx=14, pady=(2, 12))

        self.tombol_nav["absensi"] = self._tombol_nav(sidebar, "Absensi", lambda: self._set_halaman_aktif("absensi"))
        self.tombol_nav["riwayat"] = self._tombol_nav(sidebar, "Riwayat", lambda: self._set_halaman_aktif("riwayat"))

        # pengisi ruang kosong agar saklar & tombol keluar menempel di dasar sidebar
        tk.Frame(sidebar, bg=NAVY).pack(fill="both", expand=True)

        self.saklar_mode = ctk.CTkSwitch(
            sidebar, text="Mode Gelap", font=font(12), text_color=CREAM_TEXT,
            bg_color=NAVY, fg_color=NAVY_LIGHT, progress_color=GOLD, button_color="#F2EFE6",
            command=self._ganti_mode,
        )
        if ctk.get_appearance_mode() == "Dark":
            self.saklar_mode.select()
        self.saklar_mode.pack(padx=22, pady=(0, 14), anchor="w")

        ctk.CTkButton(sidebar, text="Keluar", height=40, corner_radius=8, font=font(12, "bold"),
                      fg_color="transparent", bg_color=NAVY, border_width=1, border_color=MUTED_NAVY_TEXT,
                      text_color=CREAM_TEXT, hover_color=NAVY_LIGHT,
                      command=self._logout).pack(fill="x", padx=18, pady=(0, 24))

    def _tombol_nav(self, master, teks, perintah):
        btn = ctk.CTkButton(
            master, text=teks, anchor="w", height=42, corner_radius=8, font=font(13),
            fg_color="transparent", bg_color=NAVY, text_color=CREAM_TEXT, hover_color=NAVY_LIGHT,
            command=perintah,
        )
        btn.pack(fill="x", padx=18, pady=3)
        return btn

    def _set_halaman_aktif(self, halaman):
        for kunci, btn in self.tombol_nav.items():
            aktif = kunci == halaman
            btn.configure(fg_color=NAVY_LIGHT if aktif else "transparent",
                          text_color=GOLD if aktif else CREAM_TEXT)

        for w in self.area_konten.winfo_children():
            w.destroy()

        if halaman == "riwayat":
            KontenRiwayat(self.area_konten, self.app)
        else:
            KontenAbsensi(self.area_konten, self.app)

    def _ganti_mode(self):
        ctk.set_appearance_mode("dark" if self.saklar_mode.get() else "light")

    def _logout(self):
        self.app.tampilkan_login()


# ============================================================
# KONTEN: MENU ABSENSI (pilih mata kuliah -> absen)
# ============================================================

class KontenAbsensi(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color="transparent")
        self.app = app
        self.pack(fill="both", expand=True, padx=44, pady=34)

        nama_lengkap = self.app.current_user["nama"]
        nama_depan = nama_lengkap.split()[0] if nama_lengkap.split() else nama_lengkap
        ctk.CTkLabel(self, text=f"Selamat datang, {nama_depan}", font=font(25, "bold"),
                     text_color=TEXT_PRIMARY).pack(anchor="w")
        self.lbl_jam = ctk.CTkLabel(self, text="", font=font(13), text_color=TEXT_MUTED)
        self.lbl_jam.pack(anchor="w", pady=(2, 24))
        self._perbarui_jam()

        kartu = ctk.CTkFrame(self, fg_color=CARD, corner_radius=16)
        kartu.pack(fill="x")

        ctk.CTkLabel(kartu, text="Pilih Mata Kuliah", font=font(16, "bold"),
                     text_color=TEXT_PRIMARY).pack(anchor="w", padx=28, pady=(24, 4))
        ctk.CTkLabel(kartu, text="Absensi berlaku satu kali per mata kuliah setiap harinya",
                     font=font(12), text_color=TEXT_MUTED).pack(anchor="w", padx=28, pady=(0, 14))

        self.daftar_mk = db.daftar_matakuliah()
        opsi = [f"{m['kode_mk']} — {m['nama_mk']}" for m in self.daftar_mk]

        self.combo = ctk.CTkComboBox(
            kartu, values=opsi, height=42, corner_radius=8, font=font(13),
            fg_color=CARD_SOFT, border_color=BORDER, text_color=TEXT_PRIMARY,
            button_color=GOLD, button_hover_color=GOLD_HOVER,
            dropdown_fg_color=CARD, dropdown_hover_color=CARD_SOFT, dropdown_text_color=TEXT_PRIMARY,
            command=self._pilih_matkul,
        )
        self.combo.set("Pilih mata kuliah...")
        self.combo.pack(fill="x", padx=28)

        frame_detail = ctk.CTkFrame(kartu, fg_color=CARD_SOFT, corner_radius=10)
        frame_detail.pack(fill="x", padx=28, pady=16)
        self.lbl_dosen = ctk.CTkLabel(frame_detail, text="Dosen pengampu akan tampil di sini",
                                       font=font(12), text_color=TEXT_MUTED, anchor="w")
        self.lbl_dosen.pack(fill="x", padx=16, pady=(12, 2))
        self.lbl_jadwal = ctk.CTkLabel(frame_detail, text="", font=font(12),
                                        text_color=TEXT_MUTED, anchor="w")
        self.lbl_jadwal.pack(fill="x", padx=16, pady=(0, 12))

        ctk.CTkButton(
            kartu, text="Absen Sekarang", height=46, corner_radius=10, font=font(14, "bold"),
            fg_color=GOLD, hover_color=GOLD_HOVER, text_color=NAVY_DARK,
            command=self._proses_absen,
        ).pack(fill="x", padx=28, pady=(0, 26))

        self.area_status = ctk.CTkFrame(self, fg_color="transparent")
        self.area_status.pack(fill="x", pady=(18, 0))

    def _perbarui_jam(self):
        if not self.winfo_exists():
            return
        sekarang = datetime.now()
        self.lbl_jam.configure(
            text=f"{utils.format_tanggal_lengkap(sekarang)}  •  {sekarang.strftime('%H:%M:%S')}"
        )
        self.after(1000, self._perbarui_jam)

    def _cari_matkul(self, teks):
        if " — " not in teks:
            return None
        kode = teks.split(" — ")[0]
        return next((m for m in self.daftar_mk if m["kode_mk"] == kode), None)

    def _pilih_matkul(self, pilihan):
        matkul = self._cari_matkul(pilihan)
        if matkul:
            self.lbl_dosen.configure(text=f"Dosen: {matkul['dosen']}")
            self.lbl_jadwal.configure(text=f"Jadwal: {matkul['hari']}, {matkul['jam']}")

    def _proses_absen(self):
        for w in self.area_status.winfo_children():
            w.destroy()

        matkul = self._cari_matkul(self.combo.get())
        if not matkul:
            self._tampilkan_status("Pilih mata kuliah terlebih dahulu sebelum absen.", "warning")
            return

        nim = self.app.current_user["nim"]
        # pilih opsi absen -> cek ke csv apakah sudah absen hari ini
        if db.sudah_absen_hari_ini(nim, matkul["kode_mk"]):
            # Ya, sudah absen -> tampilkan pesan
            self._tampilkan_status(f"Anda sudah absen untuk {matkul['nama_mk']} hari ini.", "warning")
        else:
            # Tidak -> simpan data -> tampilkan status berhasil
            db.simpan_absensi(nim, matkul["kode_mk"], matkul["nama_mk"])
            self._tampilkan_status(f"Absensi {matkul['nama_mk']} berhasil dicatat.", "success")

    def _tampilkan_status(self, pesan, jenis):
        warna = {"success": (SUCCESS, SUCCESS_BG), "warning": (WARNING, WARNING_BG), "error": (ERROR, ERROR_BG)}
        teks_warna, latar = warna[jenis]
        banner = ctk.CTkFrame(self.area_status, fg_color=latar, corner_radius=10)
        banner.pack(fill="x")
        ctk.CTkLabel(banner, text=pesan, font=font(13, "bold"), text_color=teks_warna).pack(padx=20, pady=14, anchor="w")


# ============================================================
# KONTEN: RIWAYAT ABSENSI
# ============================================================

class KontenRiwayat(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color="transparent")
        self.app = app
        self.pack(fill="both", expand=True, padx=44, pady=34)

        ctk.CTkLabel(self, text="Riwayat Absensi", font=font(25, "bold"), text_color=TEXT_PRIMARY).pack(anchor="w")
        ctk.CTkLabel(self, text="Catatan kehadiran yang sudah tersimpan di csv",
                     font=font(13), text_color=TEXT_MUTED).pack(anchor="w", pady=(2, 20))

        data = db.riwayat_absensi(self.app.current_user["nim"])

        kartu_stat = ctk.CTkFrame(self, fg_color=CARD, corner_radius=14)
        kartu_stat.pack(fill="x", pady=(0, 18))
        ctk.CTkLabel(kartu_stat, text=f"Total kehadiran tercatat: {len(data)}",
                     font=font(14, "bold"), text_color=TEXT_PRIMARY).pack(padx=24, pady=16, anchor="w")

        kartu_tabel = ctk.CTkFrame(self, fg_color=CARD, corner_radius=14)
        kartu_tabel.pack(fill="both", expand=True)

        if not data:
            ctk.CTkLabel(kartu_tabel, text="Belum ada riwayat absensi.",
                         font=font(14, "bold"), text_color=TEXT_PRIMARY).pack(pady=(60, 4))
            ctk.CTkLabel(kartu_tabel, text="Mulai absen lewat menu Absensi di samping.",
                         font=font(12), text_color=TEXT_MUTED).pack()
            return

        scroll = ctk.CTkScrollableFrame(kartu_tabel, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=18, pady=18)
        scroll.grid_columnconfigure(0, weight=3)
        scroll.grid_columnconfigure(1, weight=2)
        scroll.grid_columnconfigure(2, weight=1)
        scroll.grid_columnconfigure(3, weight=1)

        for kolom, teks in enumerate(["Mata Kuliah", "Tanggal", "Waktu", "Status"]):
            ctk.CTkLabel(scroll, text=teks, font=font(11, "bold"), text_color=TEXT_MUTED, anchor="w") \
                .grid(row=0, column=kolom, sticky="ew", padx=10, pady=(0, 10))

        for i, baris in enumerate(data, start=1):
            latar = CARD_SOFT if i % 2 == 0 else "transparent"
            ctk.CTkLabel(scroll, text=baris["nama_mk"], font=font(12), text_color=TEXT_PRIMARY,
                         anchor="w", fg_color=latar, corner_radius=6) \
                .grid(row=i, column=0, sticky="ew", padx=(2, 2), pady=2, ipady=7)
            ctk.CTkLabel(scroll, text=utils.format_tanggal_singkat(baris["tanggal"]), font=font(12),
                         text_color=TEXT_PRIMARY, anchor="w", fg_color=latar) \
                .grid(row=i, column=1, sticky="ew", padx=2, pady=2, ipady=7)
            ctk.CTkLabel(scroll, text=baris["waktu"], font=font(12), text_color=TEXT_PRIMARY,
                         anchor="w", fg_color=latar) \
                .grid(row=i, column=2, sticky="ew", padx=2, pady=2, ipady=7)
            ctk.CTkLabel(scroll, text=baris["status"], font=font(12, "bold"), text_color=SUCCESS,
                         anchor="w", fg_color=latar) \
                .grid(row=i, column=3, sticky="ew", padx=2, pady=2, ipady=7)


# ============================================================
# TITIK MASUK PROGRAM
# ============================================================

if __name__ == "__main__":
    app = AbsensiApp()
    app.mainloop()
"""Warna, gaya, dan komponen tampilan yang dipakai bersama oleh semua halaman."""

import tkinter as tk
from pathlib import Path
from tkinter import ttk

FOLDER_GAMBAR = Path(__file__).resolve().parent / "assets"

HIJAU_HUTAN = "#174A2C"
HIJAU_SOROT = "#205C38"
HIJAU_DAUN = "#2E7D32"
HIJAU_TERANG = "#7CB342"
HIJAU_MUDA = "#E3F0DA"
KREM = "#F8F3E6"
GARIS = "#E0D7C2"
PUTIH = "#FFFFFF"
TEKS = "#22302A"
TEKS_REDUP = "#5C685F"
MERAH = "#A5382C"
MERAH_MUDA = "#F8E2DE"
NONAKTIF = "#EEE9DD"
HURUF = "Segoe UI"


def muat_gambar(nama):
    """Mengembalikan None jika file hilang, sehingga aplikasi tetap berjalan."""
    lokasi = FOLDER_GAMBAR / nama
    return tk.PhotoImage(file=lokasi) if lokasi.exists() else None


def atur_gaya(jendela, ukuran):
    """Mengatur tampilan seluruh widget ttk di satu tempat."""
    gaya = ttk.Style(jendela)
    gaya.theme_use("clam")
    gaya.configure(".", background=KREM, foreground=TEKS, font=(HURUF, 10))

    gaya.configure("Kartu.TFrame", background=PUTIH, bordercolor=GARIS, lightcolor=PUTIH,
                   darkcolor=PUTIH, borderwidth=1, relief="solid")
    gaya.configure("Isi.TFrame", background=PUTIH)
    gaya.configure("Nilai.TFrame", background=HIJAU_MUDA)

    gaya.configure("Judul.TLabel", font=(HURUF, 19, "bold"), foreground=HIJAU_HUTAN)
    gaya.configure("Redup.TLabel", foreground=TEKS_REDUP)
    gaya.configure("Isi.TLabel", background=PUTIH)
    gaya.configure("IsiTebal.TLabel", background=PUTIH, font=(HURUF, 10, "bold"))
    gaya.configure("IsiRedup.TLabel", background=PUTIH, foreground=TEKS_REDUP)
    gaya.configure("Subjudul.TLabel", background=PUTIH, font=(HURUF, 12, "bold"))
    gaya.configure("Angka.TLabel", background=PUTIH, foreground=HIJAU_HUTAN,
                   font=(HURUF, 19, "bold"))
    gaya.configure("Nilai.TLabel", background=HIJAU_MUDA, foreground=HIJAU_HUTAN,
                   font=(HURUF, 19, "bold"))
    gaya.configure("NilaiKecil.TLabel", background=HIJAU_MUDA)

    for nama in ("TEntry", "TCombobox"):
        gaya.configure(nama, padding=6, bordercolor=GARIS, lightcolor=PUTIH, darkcolor=PUTIH,
                       fieldbackground=PUTIH, background=PUTIH, arrowcolor=HIJAU_DAUN,
                       arrowsize=ukuran(13))
        gaya.map(nama, bordercolor=[("focus", HIJAU_DAUN)], lightcolor=[("focus", HIJAU_DAUN)],
                 fieldbackground=[("readonly", PUTIH)], foreground=[("readonly", TEKS)],
                 selectbackground=[("readonly", PUTIH)], selectforeground=[("readonly", TEKS)])
    jendela.option_add("*TCombobox*Listbox.font", (HURUF, 10))
    jendela.option_add("*TCombobox*Listbox.background", PUTIH)
    jendela.option_add("*TCombobox*Listbox.selectBackground", HIJAU_DAUN)
    jendela.option_add("*TCombobox*Listbox.selectForeground", PUTIH)

    for nama, latar, teks, aktif in (("Utama.TButton", HIJAU_DAUN, PUTIH, HIJAU_HUTAN),
                                     ("Biasa.TButton", HIJAU_MUDA, HIJAU_HUTAN, "#CFE4C2"),
                                     ("Hapus.TButton", MERAH_MUDA, MERAH, "#F0CCC5")):
        gaya.configure(nama, background=latar, foreground=teks, bordercolor=latar,
                       lightcolor=latar, darkcolor=latar, padding=(14, 7),
                       font=(HURUF, 10, "bold"))
        gaya.map(nama, background=[("disabled", NONAKTIF), ("active", aktif)],
                 foreground=[("disabled", "#8A8F86")],
                 lightcolor=[("disabled", NONAKTIF), ("active", aktif)],
                 darkcolor=[("disabled", NONAKTIF), ("active", aktif)],
                 bordercolor=[("disabled", NONAKTIF), ("focus", TEKS)])

    gaya.configure("Treeview", background=PUTIH, fieldbackground=PUTIH, foreground=TEKS,
                   rowheight=ukuran(31), bordercolor=GARIS, lightcolor=PUTIH, darkcolor=PUTIH)
    gaya.map("Treeview", background=[("selected", "#CFE4C2")], foreground=[("selected", TEKS)])
    gaya.configure("Treeview.Heading", background=HIJAU_MUDA, foreground=HIJAU_HUTAN,
                   relief="flat", font=(HURUF, 10, "bold"), padding=(4, 7))
    gaya.map("Treeview.Heading", background=[("active", HIJAU_MUDA)])
    gaya.configure("Vertical.TScrollbar", background=GARIS, troughcolor=KREM, bordercolor=KREM,
                   lightcolor=GARIS, darkcolor=GARIS, arrowcolor=TEKS_REDUP)
    gaya.map("Vertical.TScrollbar", background=[("disabled", KREM)])


class Kartu(ttk.Frame):
    """Kotak putih dengan judul opsional."""

    def __init__(self, induk, judul=None):
        super().__init__(induk, style="Kartu.TFrame", padding=(16, 12))
        self.judul = tk.StringVar(value=judul or "")
        if judul:
            ttk.Label(self, textvariable=self.judul, style="Subjudul.TLabel").pack(
                anchor="w", pady=(0, 8))


class KartuAngka(Kartu):
    """Kartu statistik: ikon, keterangan, dan satu angka besar."""

    def __init__(self, induk, keterangan, ikon):
        super().__init__(induk)
        self.ikon = ikon
        if ikon:
            tk.Label(self, image=ikon, bg=PUTIH).pack(side="left", padx=(0, 14))
        teks = ttk.Frame(self, style="Isi.TFrame")
        teks.pack(side="left")
        self.angka = tk.StringVar()
        ttk.Label(teks, text=keterangan, style="IsiRedup.TLabel").pack(anchor="w")
        ttk.Label(teks, textvariable=self.angka, style="Angka.TLabel").pack(anchor="w")

    def isi(self, angka):
        self.angka.set(angka)


class Tabel(ttk.Frame):
    """ttk.Treeview dengan scrollbar, lebar kolom otomatis, dan pesan saat kosong."""

    def __init__(self, induk, kolom, pesan_kosong):
        """kolom berisi (judul, perbandingan lebar, posisi teks)."""
        super().__init__(induk, style="Isi.TFrame")
        self.kolom = kolom
        self.tree = ttk.Treeview(self, columns=[nama for nama, _, _ in kolom], show="headings",
                                 selectmode="browse", height=3)
        for nama, _, posisi in kolom:
            self.tree.heading(nama, text=nama, anchor=posisi)
            self.tree.column(nama, width=40, anchor=posisi)
        gulir = ttk.Scrollbar(self, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=gulir.set)
        gulir.pack(side="right", fill="y")
        self.tree.pack(side="left", fill="both", expand=True)
        self.tree.tag_configure("selang", background="#FBF9F3")
        self.tree.bind("<Configure>", self._bagi_lebar)
        self.pesan_kosong = ttk.Label(self.tree, text=pesan_kosong, style="IsiRedup.TLabel")

    def _bagi_lebar(self, kejadian):
        total = sum(lebar for _, lebar, _ in self.kolom)
        for nama, lebar, _ in self.kolom:
            self.tree.column(nama, width=(kejadian.width - 4) * lebar // total)

    def isi(self, daftar_baris):
        """daftar_baris berisi pasangan (id, nilai setiap kolom)."""
        self.tree.delete(*self.tree.get_children())
        for urutan, (id_baris, nilai) in enumerate(daftar_baris):
            self.tree.insert("", "end", iid=id_baris, values=nilai,
                             tags=("selang",) if urutan % 2 else ())
        if self.tree.get_children():
            self.pesan_kosong.place_forget()
        else:
            self.pesan_kosong.place(relx=0.5, rely=0.55, anchor="center")

    def id_terpilih(self):
        pilihan = self.tree.selection()
        return int(pilihan[0]) if pilihan else None

    def batalkan_pilihan(self):
        self.tree.selection_remove(*self.tree.selection())


class GrafikKomposisi(tk.Canvas):
    """Batang perbandingan berat organik dan anorganik."""

    WARNA = (HIJAU_TERANG, HIJAU_HUTAN)

    def __init__(self, induk, ukuran):
        super().__init__(induk, bg=PUTIH, highlightthickness=0, height=ukuran(92),
                         width=ukuran(240))
        self.ukuran = ukuran
        self.data = {}
        self.bind("<Configure>", lambda _kejadian: self.gambar())

    def isi(self, data):
        """data berisi {kategori: (berat, teks berat)}."""
        self.data = data
        self.gambar()

    def gambar(self):
        self.delete("all")
        lebar, u = self.winfo_width(), self.ukuran
        total = sum(berat for berat, _ in self.data.values())
        self.create_rectangle(0, 0, lebar, u(24), fill=NONAKTIF, width=0)
        kiri = 0
        for urutan, (kategori, (berat, teks_berat)) in enumerate(self.data.items()):
            bagian = berat / total if total else 0
            warna = self.WARNA[urutan]
            kanan = kiri + lebar * bagian
            self.create_rectangle(kiri, 0, kanan, u(24), fill=warna, width=0)
            kiri = kanan
            tengah = u(46) + urutan * u(28)
            self.create_rectangle(0, tengah - u(6), u(12), tengah + u(6), fill=warna, width=0)
            self.create_text(u(20), tengah, text=kategori, anchor="w", fill=TEKS,
                             font=(HURUF, 10))
            self.create_text(lebar, tengah, text=f"{teks_berat}  ({bagian:.0%})", anchor="e",
                             fill=TEKS, font=(HURUF, 10, "bold"))


class TombolMenu(tk.Frame):
    """Satu baris navigasi: penanda aktif, ikon, teks, dan warna saat disorot."""

    def __init__(self, induk, teks, ikon, ukuran, perintah):
        super().__init__(induk, bg=HIJAU_HUTAN)
        self.aktif = False
        self.ikon = ikon  # Tkinter membutuhkan gambar tetap tersimpan di memori.
        self.penanda = tk.Frame(self, bg=HIJAU_HUTAN, width=ukuran(4))
        self.penanda.pack(side="left", fill="y")
        self.tombol = tk.Button(self, text=f"  {teks}", image=ikon or "", compound="left",
                                anchor="w", padx=ukuran(16), pady=ukuran(10), bd=0,
                                relief="flat", highlightthickness=0, bg=HIJAU_HUTAN,
                                fg=KREM, cursor="hand2", activebackground=HIJAU_DAUN,
                                activeforeground=PUTIH, font=(HURUF, 11), command=perintah)
        self.tombol.pack(side="left", fill="x", expand=True)
        self.tombol.bind("<Enter>", lambda _kejadian: self._warnai(disorot=True))
        self.tombol.bind("<Leave>", lambda _kejadian: self._warnai(disorot=False))

    def atur_aktif(self, aktif):
        self.aktif = aktif
        self.tombol.configure(font=(HURUF, 11, "bold" if aktif else "normal"))
        self._warnai(disorot=False)

    def _warnai(self, disorot):
        latar = HIJAU_DAUN if self.aktif else HIJAU_SOROT if disorot else HIJAU_HUTAN
        self.tombol.configure(bg=latar, activebackground=latar)
        self.penanda.configure(bg=HIJAU_TERANG if self.aktif else latar)


class PitaPesan(tk.Label):
    """Pesan berhasil atau gagal di bawah halaman, hilang sendiri setelah beberapa detik."""

    LAMA_TAMPIL = 5000

    def __init__(self, induk):
        super().__init__(induk, bg=KREM, anchor="w", padx=24, pady=7, font=(HURUF, 10, "bold"))
        self.jadwal = None

    def tampilkan(self, teks, berhasil=True):
        self.configure(text=teks, bg=HIJAU_DAUN if berhasil else MERAH, fg=PUTIH)
        if self.jadwal:
            self.after_cancel(self.jadwal)
        self.jadwal = self.after(self.LAMA_TAMPIL, self.sembunyikan)

    def sembunyikan(self):
        self.jadwal = None
        self.configure(text="", bg=KREM)

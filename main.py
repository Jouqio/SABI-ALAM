"""Antarmuka Tkinter SABI ALAM. Jalankan dengan: python main.py"""

import re
import sqlite3
import tkinter as tk
from collections import Counter
from datetime import date
from pathlib import Path
from tkinter import messagebox, ttk

from database import Database
from exceptions import DataTidakValidError, SabiAlamError
from komponen import (HIJAU_HUTAN, HIJAU_SOROT, HURUF, KREM, GrafikKomposisi, Kartu,
                      KartuAngka, PitaPesan, Tabel, TombolMenu, atur_gaya, muat_gambar)
from models import (KELAS_SAMPAH, Nasabah, Setoran, buat_sampah, format_berat,
                    format_rupiah)

LOKASI_DATABASE = Path(__file__).resolve().parent / "sabi_alam.db"

SEMUA_NASABAH = "Semua nasabah"
PUNYA_SETORAN = "Sudah menyetor"
BELUM_SETORAN = "Belum menyetor"

# Harga contoh. Petugas tetap bisa mengetik jenis dan harga lain.
CONTOH_HARGA = {
    "Organik": {"Sisa sayur dan buah": 500, "Daun kering": 400, "Ampas tahu": 700},
    "Anorganik": {"Botol plastik": 3000, "Kardus": 2000, "Kertas": 1500, "Kaleng": 4000},
}


def baca_berat(teks):
    """Menerima '2,5' maupun '2.5', paling banyak 2 angka desimal."""
    teks = teks.strip().replace(",", ".")
    if not re.fullmatch(r"-?\d+(\.\d+)?", teks):
        raise DataTidakValidError("Berat harus berupa angka, contoh: 2,5.")
    if len(teks.partition(".")[2]) > 2:
        raise DataTidakValidError("Berat paling banyak 2 angka desimal, contoh: 2,75.")
    return float(teks)


def baca_harga(teks):
    """Menerima '3000' maupun '3.000'."""
    teks = teks.strip()
    if not re.fullmatch(r"-?(\d+|\d{1,3}(\.\d{3})+)", teks):
        raise DataTidakValidError("Harga per kg harus berupa angka bulat, contoh: 3000.")
    return int(teks.replace(".", ""))


def format_tanggal(teks_iso):
    """Mengubah '2026-12-29' menjadi '29/12/2026'."""
    return date.fromisoformat(teks_iso).strftime("%d/%m/%Y")


class AplikasiSabiAlam(tk.Tk):
    """Jendela utama: menyimpan data di memori dan mengatur perpindahan halaman."""

    def __init__(self, database):
        super().__init__()
        self.database = database
        self.daftar_nasabah = {}
        self.daftar_setoran = {}
        self.skala = max(1.0, self.winfo_fpixels("1i") / 96)

        self._atur_jendela()
        atur_gaya(self, self.ukuran)
        self._buat_menu()
        self._buat_halaman()
        self.muat_data()
        self.tampilkan("Dashboard")

    def ukuran(self, piksel):
        """Menyesuaikan ukuran dengan skala layar Windows."""
        return round(piksel * self.skala)

    def ikon(self, nama):
        return muat_gambar(f"{nama}_{20 if self.skala < 1.4 else 30}.png")

    def _atur_jendela(self):
        self.title("SABI ALAM - Sampah Bijak untuk Alam")
        self.configure(bg=KREM)
        lebar_layar, tinggi_layar = self.winfo_screenwidth(), self.winfo_screenheight()
        lebar = min(self.ukuran(1240), lebar_layar - 30)
        tinggi = min(self.ukuran(700), tinggi_layar - 90)
        kiri = (lebar_layar - lebar) // 2
        atas = max(0, (tinggi_layar - tinggi) // 2 - 35)
        self.geometry(f"{lebar}x{tinggi}+{kiri}+{atas}")
        self.minsize(min(lebar, self.ukuran(1110)), min(tinggi, self.ukuran(600)))
        self.protocol("WM_DELETE_WINDOW", self.tutup)
        self.ikon_aplikasi = muat_gambar("ikon_aplikasi.png")
        if self.ikon_aplikasi:
            self.iconphoto(True, self.ikon_aplikasi)

    def _buat_menu(self):
        menu = tk.Frame(self, bg=HIJAU_HUTAN, width=self.ukuran(212))
        menu.pack(side="left", fill="y")
        menu.pack_propagate(False)
        # Tersedia tiga ukuran logo agar gambar tidak perlu diregangkan.
        ukuran_logo = min((100, 125, 150), key=lambda persen: abs(persen - self.skala * 100))
        self.logo = muat_gambar(f"logo_sidebar_{ukuran_logo}.png")
        if self.logo:
            merek = tk.Label(menu, image=self.logo, bg=HIJAU_HUTAN, bd=0)
        else:
            merek = tk.Label(menu, text="SABI ALAM", bg=HIJAU_HUTAN, fg=KREM,
                             font=(HURUF, 18, "bold"))
        merek.pack(pady=(self.ukuran(20), self.ukuran(18)))
        tk.Frame(menu, bg=HIJAU_SOROT, height=1).pack(fill="x", padx=self.ukuran(22),
                                                      pady=(0, self.ukuran(14)))

        self.tombol_menu = {}
        for nama in ("Dashboard", "Nasabah", "Setoran"):
            baris = TombolMenu(menu, nama, self.ikon(f"menu_{nama.lower()}"), self.ukuran,
                               lambda n=nama: self.tampilkan(n))
            baris.pack(fill="x", pady=1)
            self.tombol_menu[nama] = baris
        tk.Label(menu, text="Kelola dengan Bijak,\nLestarikan Alam.", bg=HIJAU_HUTAN,
                 fg="#CFE3BE", font=(HURUF, 9)).pack(side="bottom", pady=self.ukuran(18))

    def _buat_halaman(self):
        self.pesan = PitaPesan(self)
        self.pesan.pack(side="bottom", fill="x")
        wadah = ttk.Frame(self)
        wadah.pack(side="left", fill="both", expand=True)
        wadah.rowconfigure(0, weight=1)
        wadah.columnconfigure(0, weight=1)
        self.halaman = {
            "Dashboard": HalamanDashboard(wadah, self),
            "Nasabah": HalamanNasabah(wadah, self),
            "Setoran": HalamanSetoran(wadah, self),
        }
        for halaman in self.halaman.values():
            halaman.grid(row=0, column=0, sticky="nsew")

    def tampilkan(self, nama):
        self.halaman[nama].tkraise()
        self.halaman[nama].focus_set()
        for nama_menu, baris in self.tombol_menu.items():
            baris.atur_aktif(nama_menu == nama)

    def muat_data(self):
        """Memuat ulang objek dari database, lalu menyegarkan semua halaman."""
        self.daftar_nasabah = self.database.ambil_nasabah()
        self.daftar_setoran = self.database.ambil_setoran(self.daftar_nasabah)
        for halaman in self.halaman.values():
            halaman.segarkan()

    def setoran_milik(self, nasabah):
        return [setoran for setoran in self.daftar_setoran.values()
                if setoran.nasabah is nasabah]

    def total_tabungan(self, nasabah):
        return sum(setoran.nilai for setoran in self.setoran_milik(nasabah))

    def tutup(self):
        self.database.tutup()
        self.destroy()


class Halaman(ttk.Frame):
    """Induk semua halaman: judul dan area isi."""

    JUDUL = ""
    KETERANGAN = ""

    def __init__(self, induk, aplikasi):
        super().__init__(induk, padding=(24, 16, 24, 10))
        self.aplikasi = aplikasi
        ttk.Label(self, text=self.JUDUL, style="Judul.TLabel").pack(anchor="w")
        ttk.Label(self, text=self.KETERANGAN, style="Redup.TLabel").pack(anchor="w",
                                                                       pady=(0, 12))
        self.isi = ttk.Frame(self)
        self.isi.pack(fill="both", expand=True)
        self._buat_isi()

    def _buat_isi(self):
        raise NotImplementedError

    def segarkan(self):
        raise NotImplementedError


class HalamanDashboard(Halaman):
    JUDUL = "Dashboard"
    KETERANGAN = "Ringkasan kegiatan bank sampah"

    def _buat_isi(self):
        baris = ttk.Frame(self.isi)
        baris.pack(fill="x")
        self.kartu = {}
        for urutan, (kunci, keterangan) in enumerate((
                ("nasabah", "Jumlah nasabah"), ("berat", "Total sampah terkumpul"),
                ("nilai", "Total nilai setoran"))):
            kartu = KartuAngka(baris, keterangan, self.aplikasi.ikon(f"kartu_{kunci}"))
            baris.columnconfigure(urutan, weight=1, uniform="kartu")
            kartu.grid(row=0, column=urutan, sticky="ew", padx=(0 if urutan == 0 else 14, 0))
            self.kartu[kunci] = kartu

        bawah = ttk.Frame(self.isi)
        bawah.pack(fill="both", expand=True, pady=(14, 0))
        kiri = ttk.Frame(bawah)
        kiri.pack(side="left", fill="y", padx=(0, 14))
        komposisi = Kartu(kiri, "Komposisi sampah")
        komposisi.pack(fill="x")
        self.grafik = GrafikKomposisi(komposisi, self.aplikasi.ukuran)
        self.grafik.pack(fill="x")

        aktivitas = Kartu(kiri, "Ringkasan aktivitas")
        aktivitas.pack(fill="both", expand=True, pady=(14, 0))
        self.aktivitas = {}
        for nama in ("Setoran terakhir", "Tabungan terbesar", "Jenis terbanyak"):
            self.aktivitas[nama] = tk.StringVar()
            ttk.Label(aktivitas, text=nama, style="IsiRedup.TLabel").pack(anchor="w")
            ttk.Label(aktivitas, textvariable=self.aktivitas[nama], style="IsiTebal.TLabel",
                      wraplength=self.aplikasi.ukuran(240)).pack(anchor="w", pady=(0, 6))

        terbaru = Kartu(bawah, "Transaksi terbaru")
        terbaru.pack(side="left", fill="both", expand=True)
        self.tabel = Tabel(terbaru, (
            ("Tanggal", 92, "w"), ("Nasabah", 122, "w"), ("Jenis sampah", 150, "w"),
            ("Kg", 46, "e"), ("Nilai", 90, "e")), "Belum ada setoran.")
        self.tabel.pack(fill="both", expand=True)

    def segarkan(self):
        semua = list(self.aplikasi.daftar_setoran.values())
        self.kartu["nasabah"].isi(len(self.aplikasi.daftar_nasabah))
        self.kartu["berat"].isi(f"{format_berat(sum(s.berat for s in semua))} kg")
        self.kartu["nilai"].isi(format_rupiah(sum(s.nilai for s in semua)))

        berat_kategori = {kategori: sum(s.berat for s in semua if s.sampah.KATEGORI == kategori)
                          for kategori in KELAS_SAMPAH}
        self.grafik.isi({kategori: (berat, f"{format_berat(berat)} kg")
                         for kategori, berat in berat_kategori.items()})
        self._segarkan_aktivitas(semua)
        self.tabel.isi((s.id_setoran, (format_tanggal(s.tanggal), s.nasabah.nama, s.sampah.nama,
                                       format_berat(s.berat), format_rupiah(s.nilai)))
                       for s in semua[:10])

    def _segarkan_aktivitas(self, semua):
        if not semua:
            for teks in self.aktivitas.values():
                teks.set("-")
            return
        terakhir = semua[0]
        penabung = max(self.aplikasi.daftar_nasabah.values(), key=self.aplikasi.total_tabungan)
        berat_jenis = Counter()
        for setoran in semua:
            berat_jenis[setoran.sampah.nama] += setoran.berat
        jenis, berat = berat_jenis.most_common(1)[0]
        self.aktivitas["Setoran terakhir"].set(
            f"{terakhir.nasabah}, {format_tanggal(terakhir.tanggal)}")
        self.aktivitas["Tabungan terbesar"].set(
            f"{penabung}, {format_rupiah(self.aplikasi.total_tabungan(penabung))}")
        self.aktivitas["Jenis terbanyak"].set(f"{jenis}, {format_berat(berat)} kg")


class HalamanCrud(Halaman):
    """Induk halaman yang punya form, tombol CRUD, dan tabel."""

    NAMA_DATA = ""

    def __init__(self, induk, aplikasi):
        self.terpilih = None
        super().__init__(induk, aplikasi)
        self.tabel.tree.bind("<<TreeviewSelect>>", self.pilih_baris)
        self.kosongkan_form()

    def simpan(self):
        raise NotImplementedError

    def ubah(self):
        raise NotImplementedError

    def hapus(self):
        raise NotImplementedError

    def ambil_objek(self, id_data):
        """Mengambil objek dari dictionary berdasarkan ID baris tabel."""
        raise NotImplementedError

    def tampilkan_di_form(self):
        """Mengisi form dari objek self.terpilih."""
        raise NotImplementedError

    def bersihkan_isian(self):
        raise NotImplementedError

    def buat_isian(self, induk, label, variabel, pilihan=None, bebas_ketik=False, lebar=12):
        """Membuat label dan entry, atau combobox jika ada pilihan."""
        bingkai = ttk.Frame(induk, style="Isi.TFrame")
        ttk.Label(bingkai, text=label, style="IsiRedup.TLabel").pack(anchor="w", pady=(0, 2))
        if pilihan is None:
            isian = ttk.Entry(bingkai, textvariable=variabel, width=lebar, font=(HURUF, 10))
        else:
            isian = ttk.Combobox(bingkai, textvariable=variabel, values=pilihan, width=lebar,
                                 font=(HURUF, 10),
                                 state="normal" if bebas_ketik else "readonly")
        isian.pack(fill="x")
        isian.bind("<Return>", self.tekan_enter)
        isian.bind("<Escape>", lambda _kejadian: self.kosongkan_form())
        isian.bingkai = bingkai
        return isian

    def buat_tombol(self, induk):
        """Mengembalikan dictionary tombol: simpan, ubah, hapus, kosongkan."""
        return {
            "simpan": ttk.Button(induk, text="Simpan", style="Utama.TButton",
                                 command=self.simpan),
            "ubah": ttk.Button(induk, text="Ubah", style="Biasa.TButton", command=self.ubah),
            "hapus": ttk.Button(induk, text="Hapus", style="Hapus.TButton", command=self.hapus),
            "kosongkan": ttk.Button(induk, text="Kosongkan", style="Biasa.TButton",
                                    command=self.kosongkan_form),
        }

    def _atur_mode(self):
        """Simpan untuk data baru; Ubah dan Hapus hanya saat ada baris terpilih."""
        ada = self.terpilih is not None
        self.kartu_form.judul.set(f"{'Ubah' if ada else 'Tambah'} {self.NAMA_DATA}")
        self.tombol["simpan"].state(["disabled" if ada else "!disabled"])
        for nama in ("ubah", "hapus"):
            self.tombol[nama].state(["!disabled" if ada else "disabled"])

    def tekan_enter(self, _kejadian):
        if self.terpilih:
            self.ubah()
        else:
            self.simpan()

    def pilih_baris(self, _kejadian=None):
        id_data = self.tabel.id_terpilih()
        if id_data is None:
            return
        self.terpilih = self.ambil_objek(id_data)
        self.tampilkan_di_form()
        self._atur_mode()

    def kosongkan_form(self):
        self.terpilih = None
        self.tabel.batalkan_pilihan()
        self.bersihkan_isian()
        self._atur_mode()

    def konfirmasi_hapus(self):
        return messagebox.askyesno(f"Hapus {self.NAMA_DATA}",
                                   f"Hapus data ini?\n\n{self.terpilih}", parent=self)

    def jalankan(self, aksi, pesan_berhasil, isian_fokus):
        """Menjalankan aksi CRUD dan menampilkan hasilnya tanpa membuat aplikasi berhenti."""
        try:
            aksi()
        except SabiAlamError as error:
            self.aplikasi.pesan.tampilkan(f"Belum berhasil. {error}", berhasil=False)
            messagebox.showerror("Periksa kembali", str(error), parent=self)
        except sqlite3.Error as error:
            self.aplikasi.pesan.tampilkan("Database bermasalah.", berhasil=False)
            messagebox.showerror("Database bermasalah", str(error), parent=self)
        else:
            self.aplikasi.muat_data()
            self.kosongkan_form()
            self.aplikasi.pesan.tampilkan(pesan_berhasil)
        finally:
            isian_fokus.focus_set()


class HalamanNasabah(HalamanCrud):
    JUDUL = "Nasabah"
    KETERANGAN = "Kelola data nasabah dan lihat total tabungannya"
    NAMA_DATA = "nasabah"

    def _buat_isi(self):
        self.nama = tk.StringVar()
        self.no_hp = tk.StringVar()
        self.kata_cari = tk.StringVar()
        self.saringan = tk.StringVar(value=SEMUA_NASABAH)
        self.ringkasan = tk.StringVar()

        self.kartu_form = Kartu(self.isi, "Tambah nasabah")
        self.kartu_form.pack(side="left", fill="y", padx=(0, 14))
        self.isian_nama = self.buat_isian(self.kartu_form, "Nama", self.nama, lebar=22)
        self.isian_nama.bingkai.pack(fill="x", pady=(0, 10))
        self.buat_isian(self.kartu_form, "Nomor HP (boleh kosong)", self.no_hp).bingkai.pack(
            fill="x", pady=(0, 14))
        kotak = ttk.Frame(self.kartu_form, style="Isi.TFrame")
        kotak.pack(fill="x")
        kotak.columnconfigure((0, 1), weight=1, uniform="tombol")
        self.tombol = self.buat_tombol(kotak)
        for urutan, tombol in enumerate(self.tombol.values()):
            tombol.grid(row=urutan // 2, column=urutan % 2, sticky="ew", padx=3, pady=3)
        ttk.Label(self.kartu_form, text="Klik baris di tabel untuk mengubah atau menghapus.",
                  style="IsiRedup.TLabel", wraplength=self.aplikasi.ukuran(220)).pack(
            anchor="w", pady=(12, 0))

        kartu = Kartu(self.isi, "Daftar nasabah")
        kartu.pack(side="left", fill="both", expand=True)
        alat = ttk.Frame(kartu, style="Isi.TFrame")
        alat.pack(fill="x", pady=(0, 10))
        ttk.Label(alat, text="Cari nama/HP", style="IsiRedup.TLabel").pack(
            side="left", padx=(0, 8))
        ttk.Entry(alat, textvariable=self.kata_cari, font=(HURUF, 10), width=14).pack(
            side="left", fill="x", expand=True)
        pilihan = ttk.Combobox(alat, textvariable=self.saringan, state="readonly", width=17,
                               values=(SEMUA_NASABAH, PUNYA_SETORAN, BELUM_SETORAN),
                               font=(HURUF, 10))
        pilihan.pack(side="left", padx=(10, 0))
        ttk.Label(kartu, textvariable=self.ringkasan, style="IsiRedup.TLabel").pack(
            side="bottom", anchor="e", pady=(8, 0))
        self.tabel = Tabel(kartu, (
            ("Nama", 146, "w"), ("Nomor HP", 120, "w"), ("Transaksi", 96, "e"),
            ("Total tabungan", 134, "e")), "Tidak ada nasabah yang cocok.")
        self.tabel.pack(fill="both", expand=True)
        self.kata_cari.trace_add("write", self.segarkan)
        self.saringan.trace_add("write", self.segarkan)

    def ambil_objek(self, id_data):
        return self.aplikasi.daftar_nasabah[id_data]

    def _cocok(self, nasabah):
        kata = self.kata_cari.get().strip().lower()
        jumlah = len(self.aplikasi.setoran_milik(nasabah))
        sesuai_saringan = {SEMUA_NASABAH: True, PUNYA_SETORAN: jumlah > 0,
                           BELUM_SETORAN: jumlah == 0}[self.saringan.get()]
        return sesuai_saringan and (kata in nasabah.nama.lower() or kata in nasabah.no_hp)

    def segarkan(self, *_):
        if self.terpilih:
            self.kosongkan_form()
        terlihat = [n for n in self.aplikasi.daftar_nasabah.values() if self._cocok(n)]
        self.tabel.isi((n.id_nasabah, (n.nama, n.no_hp or "-",
                                       len(self.aplikasi.setoran_milik(n)),
                                       format_rupiah(self.aplikasi.total_tabungan(n))))
                       for n in terlihat)
        self.ringkasan.set(f"{len(terlihat)} dari {len(self.aplikasi.daftar_nasabah)} nasabah")

    def tampilkan_di_form(self):
        self.nama.set(self.terpilih.nama)
        self.no_hp.set(self.terpilih.no_hp)

    def bersihkan_isian(self):
        self.nama.set("")
        self.no_hp.set("")

    def _baca_form(self, id_nasabah=None):
        return Nasabah(self.nama.get(), self.no_hp.get(), id_nasabah)

    def simpan(self):
        self.jalankan(lambda: self.aplikasi.database.tambah_nasabah(self._baca_form()),
                      "Nasabah berhasil ditambahkan.", self.isian_nama)

    def ubah(self):
        id_nasabah = self.terpilih.id_nasabah
        self.jalankan(lambda: self.aplikasi.database.ubah_nasabah(self._baca_form(id_nasabah)),
                      "Data nasabah berhasil diubah.", self.isian_nama)

    def hapus(self):
        nasabah = self.terpilih
        if self.konfirmasi_hapus():
            self.jalankan(lambda: self.aplikasi.database.hapus_nasabah(nasabah),
                          "Nasabah berhasil dihapus.", self.isian_nama)


class HalamanSetoran(HalamanCrud):
    JUDUL = "Setoran"
    KETERANGAN = "Catat setoran sampah, nilainya dihitung otomatis"
    NAMA_DATA = "setoran"

    def _buat_isi(self):
        self.nasabah = tk.StringVar()
        self.kategori = tk.StringVar()
        self.jenis = tk.StringVar()
        self.kondisi = tk.StringVar()
        self.berat = tk.StringVar()
        self.harga = tk.StringVar()
        self.perkiraan = tk.StringVar()
        self.aturan = tk.StringVar()
        self.saringan = tk.StringVar(value=SEMUA_NASABAH)
        self.ringkasan = tk.StringVar()
        self.pilihan_nasabah = {}

        self._buat_form()
        self._buat_riwayat()
        for variabel in (self.kategori, self.jenis, self.kondisi, self.berat, self.harga):
            variabel.trace_add("write", self.hitung_perkiraan)

    def _buat_form(self):
        self.kartu_form = Kartu(self.isi, "Tambah setoran")
        self.kartu_form.pack(fill="x")
        badan = ttk.Frame(self.kartu_form, style="Isi.TFrame")
        badan.pack(fill="x")

        kotak = ttk.Frame(badan, style="Nilai.TFrame", padding=(16, 10))
        kotak.pack(side="right", fill="y", padx=(16, 0))
        ttk.Label(kotak, text="Nilai setoran", style="NilaiKecil.TLabel").pack(anchor="w")
        ttk.Label(kotak, textvariable=self.perkiraan, style="Nilai.TLabel").pack(anchor="w")
        ttk.Label(kotak, textvariable=self.aturan, style="NilaiKecil.TLabel", width=32,
                  wraplength=self.aplikasi.ukuran(250)).pack(anchor="w")

        isian = ttk.Frame(badan, style="Isi.TFrame")
        isian.pack(side="left", fill="both", expand=True)
        self.isian_nasabah = self.buat_isian(isian, "Nasabah", self.nasabah, pilihan=())
        self.isian_kategori = self.buat_isian(isian, "Kategori", self.kategori,
                                              pilihan=tuple(KELAS_SAMPAH))
        self.isian_kondisi = self.buat_isian(isian, "Kondisi", self.kondisi, pilihan=())
        self.isian_jenis = self.buat_isian(isian, "Jenis sampah", self.jenis, pilihan=(),
                                           bebas_ketik=True)
        self.isian_berat = self.buat_isian(isian, "Berat (kg)", self.berat)
        isian_harga = self.buat_isian(isian, "Harga per kg (Rp)", self.harga)
        for urutan, widget in enumerate((self.isian_nasabah, self.isian_kategori,
                                         self.isian_kondisi, self.isian_jenis,
                                         self.isian_berat, isian_harga)):
            baris, kolom = divmod(urutan, 3)
            widget.bingkai.grid(row=baris, column=kolom, sticky="ew",
                                padx=(0 if kolom == 0 else 12, 0), pady=(0 if baris == 0 else 8, 0))
        for kolom, bobot in enumerate((4, 3, 3)):
            isian.columnconfigure(kolom, weight=bobot)
        self.isian_kategori.bind("<<ComboboxSelected>>", self.ganti_kategori)
        self.isian_jenis.bind("<<ComboboxSelected>>", self.isi_contoh_harga)

        aksi = ttk.Frame(self.kartu_form, style="Isi.TFrame")
        aksi.pack(fill="x", pady=(12, 0))
        self.tombol = self.buat_tombol(aksi)
        for tombol in self.tombol.values():
            tombol.pack(side="left", padx=(0, 8))
        ttk.Label(aksi, text="Klik baris tabel untuk mengubah.",
                  style="IsiRedup.TLabel").pack(side="left", padx=(8, 0))

    def _buat_riwayat(self):
        kartu = Kartu(self.isi)
        kartu.pack(fill="both", expand=True, pady=(14, 0))
        atas = ttk.Frame(kartu, style="Isi.TFrame")
        atas.pack(fill="x", pady=(0, 8))
        ttk.Label(atas, text="Riwayat setoran", style="Subjudul.TLabel").pack(side="left")
        self.isian_saringan = ttk.Combobox(atas, textvariable=self.saringan, state="readonly",
                                           width=24, font=(HURUF, 10))
        self.isian_saringan.pack(side="right")
        self.isian_saringan.bind("<<ComboboxSelected>>", lambda _kejadian: self.isi_tabel())
        ttk.Label(atas, textvariable=self.ringkasan, style="IsiRedup.TLabel").pack(
            side="right", padx=(0, 14))
        self.tabel = Tabel(kartu, (
            ("Tanggal", 92, "w"), ("Nasabah", 140, "w"), ("Jenis sampah", 160, "w"),
            ("Kategori", 88, "w"), ("Kondisi", 74, "w"), ("Berat (kg)", 82, "e"),
            ("Nilai", 94, "e")), "Belum ada setoran.")
        self.tabel.pack(fill="both", expand=True)

    # ---------- Menampilkan data ----------

    def ambil_objek(self, id_data):
        return self.aplikasi.daftar_setoran[id_data]

    def segarkan(self):
        # Nomor ID ikut ditampilkan agar dua nasabah bernama sama tetap bisa dibedakan.
        self.pilihan_nasabah = {self._label(nasabah): nasabah
                                for nasabah in self.aplikasi.daftar_nasabah.values()}
        self.isian_nasabah.configure(values=tuple(self.pilihan_nasabah))
        self.isian_saringan.configure(values=(SEMUA_NASABAH, *self.pilihan_nasabah))
        if self.nasabah.get() not in self.pilihan_nasabah:
            self.nasabah.set("")
        if self.saringan.get() not in self.pilihan_nasabah:
            self.saringan.set(SEMUA_NASABAH)
        self.isi_tabel()

    @staticmethod
    def _label(nasabah):
        return f"{nasabah.nama} (#{nasabah.id_nasabah})"

    def isi_tabel(self):
        if self.terpilih:
            self.kosongkan_form()
        nasabah = self.pilihan_nasabah.get(self.saringan.get())
        terlihat = (list(self.aplikasi.daftar_setoran.values()) if nasabah is None
                    else self.aplikasi.setoran_milik(nasabah))
        self.tabel.isi((s.id_setoran, (format_tanggal(s.tanggal), s.nasabah.nama, s.sampah.nama,
                                       s.sampah.KATEGORI, s.sampah.kondisi,
                                       format_berat(s.berat), format_rupiah(s.nilai)))
                       for s in terlihat)
        self.ringkasan.set(f"{len(terlihat)} setoran, "
                           f"{format_berat(sum(s.berat for s in terlihat))} kg, "
                           f"{format_rupiah(sum(s.nilai for s in terlihat))}")

    def tampilkan_di_form(self):
        sampah = self.terpilih.sampah
        self.nasabah.set(self._label(self.terpilih.nasabah))
        self.kategori.set(sampah.KATEGORI)
        self._isi_pilihan_kategori()
        self.kondisi.set(sampah.kondisi)
        self.jenis.set(sampah.nama)
        self.berat.set(format_berat(self.terpilih.berat))
        self.harga.set(f"{sampah.harga_per_kg:.0f}")

    # ---------- Form ----------

    def _isi_pilihan_kategori(self):
        kategori = self.kategori.get()
        self.isian_kondisi.configure(values=KELAS_SAMPAH[kategori].PILIHAN_KONDISI)
        self.isian_jenis.configure(values=tuple(CONTOH_HARGA[kategori]))

    def ganti_kategori(self, _kejadian=None):
        self._isi_pilihan_kategori()
        self.kondisi.set(KELAS_SAMPAH[self.kategori.get()].PILIHAN_KONDISI[0])
        self.jenis.set("")
        self.harga.set("")

    def isi_contoh_harga(self, _kejadian=None):
        self.harga.set(CONTOH_HARGA[self.kategori.get()][self.jenis.get()])

    def bersihkan_isian(self):
        self.nasabah.set("")
        self.berat.set("")
        self.kategori.set("Organik")
        self.ganti_kategori()

    def _baca_sampah(self):
        return buat_sampah(self.kategori.get(), self.jenis.get(), baca_harga(self.harga.get()),
                           self.kondisi.get())

    def _baca_form(self, tanggal=None, id_setoran=None):
        nasabah = self.pilihan_nasabah.get(self.nasabah.get())
        if nasabah is None:
            raise DataTidakValidError("Pilih nasabah terlebih dahulu.")
        return Setoran(nasabah, self._baca_sampah(), baca_berat(self.berat.get()), tanggal,
                       id_setoran)

    def hitung_perkiraan(self, *_):
        """Menampilkan nilai saat petugas masih mengetik."""
        try:
            berat = baca_berat(self.berat.get())
            sampah = self._baca_sampah()
            nilai = Setoran(None, sampah, berat).nilai
        except SabiAlamError:
            self.perkiraan.set("Rp0")
            self.aturan.set("Lengkapi jenis, berat, dan harga.")
        else:
            self.perkiraan.set(format_rupiah(nilai))
            self.aturan.set(sampah.jelaskan_aturan(berat))

    # ---------- CRUD ----------

    def simpan(self):
        self.jalankan(lambda: self.aplikasi.database.tambah_setoran(self._baca_form()),
                      "Setoran berhasil disimpan.", self.isian_berat)

    def ubah(self):
        lama = self.terpilih
        self.jalankan(
            lambda: self.aplikasi.database.ubah_setoran(
                self._baca_form(lama.tanggal, lama.id_setoran)),
            "Setoran berhasil diubah.", self.isian_berat)

    def hapus(self):
        setoran = self.terpilih
        if self.konfirmasi_hapus():
            self.jalankan(lambda: self.aplikasi.database.hapus_setoran(setoran),
                          "Setoran berhasil dihapus.", self.isian_berat)


def tajamkan_tampilan_windows():
    """Mencegah teks buram di layar Windows dengan skala di atas 100%."""
    try:
        from ctypes import windll
        windll.shcore.SetProcessDpiAwareness(1)
    except (ImportError, AttributeError, OSError):
        pass


if __name__ == "__main__":
    tajamkan_tampilan_windows()
    AplikasiSabiAlam(Database(LOKASI_DATABASE)).mainloop()

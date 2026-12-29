"""Koneksi SQLite dan seluruh query CRUD SABI ALAM."""

import sqlite3

from exceptions import NasabahPunyaSetoranError
from models import Nasabah, Setoran, buat_sampah


class Database:
    """Satu-satunya bagian aplikasi yang menulis SQL."""

    def __init__(self, lokasi):
        self.koneksi = sqlite3.connect(lokasi)
        self.koneksi.execute("PRAGMA foreign_keys = ON")
        self._buat_tabel()

    def _buat_tabel(self):
        with self.koneksi:
            self.koneksi.execute("""
                CREATE TABLE IF NOT EXISTS nasabah (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nama TEXT NOT NULL,
                    no_hp TEXT NOT NULL DEFAULT ''
                )""")
            self.koneksi.execute("""
                CREATE TABLE IF NOT EXISTS setoran (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nasabah_id INTEGER NOT NULL REFERENCES nasabah(id) ON DELETE RESTRICT,
                    tanggal TEXT NOT NULL,
                    kategori TEXT NOT NULL,
                    jenis_sampah TEXT NOT NULL,
                    kondisi TEXT NOT NULL,
                    harga_per_kg REAL NOT NULL,
                    berat REAL NOT NULL
                )""")

    def _tulis(self, sql, data):
        # "with" melakukan commit jika berhasil dan rollback jika gagal.
        with self.koneksi:
            return self.koneksi.execute(sql, data)

    # ---------- Nasabah ----------

    def tambah_nasabah(self, nasabah):
        kursor = self._tulis("INSERT INTO nasabah (nama, no_hp) VALUES (?, ?)",
                             (nasabah.nama, nasabah.no_hp))
        nasabah.id_nasabah = kursor.lastrowid

    def ambil_nasabah(self):
        """Mengembalikan dictionary of objects: {id: Nasabah}."""
        daftar = {}
        sql = "SELECT id, nama, no_hp FROM nasabah ORDER BY nama COLLATE NOCASE"
        for id_nasabah, nama, no_hp in self.koneksi.execute(sql):
            daftar[id_nasabah] = Nasabah(nama, no_hp, id_nasabah)
        return daftar

    def ubah_nasabah(self, nasabah):
        self._tulis("UPDATE nasabah SET nama = ?, no_hp = ? WHERE id = ?",
                    (nasabah.nama, nasabah.no_hp, nasabah.id_nasabah))

    def hapus_nasabah(self, nasabah):
        try:
            self._tulis("DELETE FROM nasabah WHERE id = ?", (nasabah.id_nasabah,))
        except sqlite3.IntegrityError as error:
            raise NasabahPunyaSetoranError(
                f"{nasabah} masih memiliki setoran. Hapus setorannya terlebih dahulu."
            ) from error

    # ---------- Setoran ----------

    def tambah_setoran(self, setoran):
        kursor = self._tulis(
            """INSERT INTO setoran (nasabah_id, tanggal, kategori, jenis_sampah,
                                    kondisi, harga_per_kg, berat)
               VALUES (?, ?, ?, ?, ?, ?, ?)""", self._data_setoran(setoran))
        setoran.id_setoran = kursor.lastrowid

    def ambil_setoran(self, daftar_nasabah):
        """Mengembalikan dictionary of objects: {id: Setoran}, terbaru lebih dulu."""
        daftar = {}
        sql = """SELECT id, nasabah_id, tanggal, kategori, jenis_sampah,
                        kondisi, harga_per_kg, berat
                 FROM setoran ORDER BY tanggal DESC, id DESC"""
        for baris in self.koneksi.execute(sql):
            id_setoran, nasabah_id, tanggal, kategori, jenis, kondisi, harga, berat = baris
            sampah = buat_sampah(kategori, jenis, harga, kondisi)
            daftar[id_setoran] = Setoran(daftar_nasabah[nasabah_id], sampah, berat,
                                         tanggal, id_setoran)
        return daftar

    def ubah_setoran(self, setoran):
        self._tulis(
            """UPDATE setoran SET nasabah_id = ?, tanggal = ?, kategori = ?, jenis_sampah = ?,
                                  kondisi = ?, harga_per_kg = ?, berat = ?
               WHERE id = ?""", self._data_setoran(setoran) + (setoran.id_setoran,))

    def hapus_setoran(self, setoran):
        self._tulis("DELETE FROM setoran WHERE id = ?", (setoran.id_setoran,))

    @staticmethod
    def _data_setoran(setoran):
        sampah = setoran.sampah
        return (setoran.nasabah.id_nasabah, setoran.tanggal, sampah.KATEGORI, sampah.nama,
                sampah.kondisi, sampah.harga_per_kg, setoran.berat)

    def tutup(self):
        self.koneksi.close()

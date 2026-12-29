"""Pengujian integrasi: tombol GUI, model, dan database bekerja bersama."""

import tempfile
import tkinter as tk
import unittest
from pathlib import Path
from unittest.mock import patch

from database import Database
from main import BELUM_SETORAN, AplikasiSabiAlam


class UjiTampilan(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.lokasi = Path(self.folder.name) / "uji.db"
        self.kesalahan_tak_terduga = []
        self.buka()
        for nama_fungsi, hasil in (("showerror", None), ("askyesno", True)):
            tiruan = patch(f"main.messagebox.{nama_fungsi}", return_value=hasil)
            setattr(self, nama_fungsi, tiruan.start())
            self.addCleanup(tiruan.stop)

    def buka(self):
        try:
            self.app = AplikasiSabiAlam(Database(self.lokasi))
        except tk.TclError as error:
            self.skipTest(f"Tidak ada layar: {error}")
        self.app.report_callback_exception = (
            lambda *error: self.kesalahan_tak_terduga.append(error))
        self.nasabah = self.app.halaman["Nasabah"]
        self.setoran = self.app.halaman["Setoran"]

    def tearDown(self):
        self.app.update()
        self.app.tutup()
        self.folder.cleanup()
        self.assertEqual(self.kesalahan_tak_terduga, [])

    def tambah_nasabah(self, nama):
        self.nasabah.nama.set(nama)
        self.nasabah.tombol["simpan"].invoke()

    def isi_setoran(self, label, kategori, kondisi, berat):
        self.setoran.nasabah.set(label)
        self.setoran.kategori.set(kategori)
        self.setoran.ganti_kategori()
        self.setoran.kondisi.set(kondisi)
        self.setoran.jenis.set("Contoh")
        self.setoran.harga.set("3.000")
        self.setoran.berat.set(berat)

    def pilih(self, halaman, id_data):
        halaman.tabel.tree.selection_set(id_data)
        self.app.update()

    def test_semua_halaman_bisa_dibuka(self):
        for nama in ("Nasabah", "Setoran", "Dashboard"):
            self.app.tombol_menu[nama].tombol.invoke()
            self.app.update()

    def test_crud_nasabah_dan_pencarian(self):
        self.tambah_nasabah("Sari")
        self.tambah_nasabah("Budi")
        self.nasabah.kata_cari.set("sar")
        self.assertEqual(self.nasabah.tabel.tree.get_children(), ("1",))
        self.pilih(self.nasabah, 1)
        self.nasabah.nama.set("Sari Dewi")
        self.nasabah.tombol["ubah"].invoke()
        self.assertEqual(self.app.daftar_nasabah[1].nama, "Sari Dewi")
        self.nasabah.kata_cari.set("")
        self.pilih(self.nasabah, 2)
        self.nasabah.tombol["hapus"].invoke()
        self.assertEqual(list(self.app.daftar_nasabah), [1])

    def test_crud_setoran_dashboard_dan_penyimpanan(self):
        self.tambah_nasabah("Sari")
        self.isi_setoran("Sari (#1)", "Anorganik", "Bersih", "10")
        self.assertEqual(self.setoran.perkiraan.get(), "Rp31.500")
        self.setoran.tombol["simpan"].invoke()
        self.assertEqual(self.app.halaman["Dashboard"].kartu["nilai"].angka.get(), "Rp31.500")
        self.nasabah.saringan.set(BELUM_SETORAN)
        self.assertEqual(self.nasabah.tabel.tree.get_children(), ())

        self.pilih(self.setoran, 1)
        self.setoran.berat.set("2,5")
        self.setoran.tombol["ubah"].invoke()
        self.app.tutup()
        self.buka()
        self.assertEqual(self.app.daftar_setoran[1].nilai, 7500)

        self.pilih(self.setoran, 1)
        self.setoran.tombol["hapus"].invoke()
        self.assertEqual(self.app.daftar_setoran, {})

    def test_input_salah_ditolak_dan_isian_tidak_hilang(self):
        self.tambah_nasabah("Sari")
        for berat, pesan in (("-5", "Berat harus lebih dari 0."), ("0", "Berat harus lebih dari 0."),
                             ("abc", "Berat harus berupa angka, contoh: 2,5."),
                             ("", "Berat harus berupa angka, contoh: 2,5."),
                             ("1e5", "Berat harus berupa angka, contoh: 2,5."),
                             ("1.500", "Berat paling banyak 2 angka desimal, contoh: 2,75.")):
            with self.subTest(berat=berat):
                self.isi_setoran("Sari (#1)", "Organik", "Basah", berat)
                self.setoran.tombol["simpan"].invoke()
                self.assertEqual(self.showerror.call_args.args[1], pesan)
                self.assertEqual(self.setoran.berat.get(), berat)
        self.assertEqual(self.app.daftar_setoran, {})

    def test_nasabah_yang_punya_setoran_tidak_terhapus(self):
        self.tambah_nasabah("Sari")
        self.isi_setoran("Sari (#1)", "Organik", "Kering", "3")
        self.setoran.tombol["simpan"].invoke()
        self.pilih(self.nasabah, 1)
        self.nasabah.tombol["hapus"].invoke()
        self.assertIn("masih memiliki setoran", self.showerror.call_args.args[1])
        self.assertEqual(len(self.app.daftar_nasabah), 1)

    def test_batal_menghapus_tidak_mengubah_data(self):
        self.tambah_nasabah("Sari")
        self.askyesno.return_value = False
        self.pilih(self.nasabah, 1)
        self.nasabah.tombol["hapus"].invoke()
        self.assertEqual(len(self.app.daftar_nasabah), 1)


if __name__ == "__main__":
    unittest.main()

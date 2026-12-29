"""Pengujian otomatis. Jalankan dengan: python -m unittest -v"""

import tempfile
import unittest
from pathlib import Path

from database import Database
from exceptions import DataTidakValidError, NasabahPunyaSetoranError
from models import (Nasabah, Sampah, SampahAnorganik, SampahOrganik, Setoran,
                    bulatkan_rupiah, format_rupiah)


class UjiModel(unittest.TestCase):
    def test_sampah_abstrak_tidak_bisa_dibuat(self):
        with self.assertRaises(TypeError):
            Sampah("Umum", 1000)

    def test_organik_basah_dipotong_10_persen(self):
        self.assertEqual(SampahOrganik("Sisa sayur", 500, "Basah").hitung_nilai(10), 4500)
        self.assertEqual(SampahOrganik("Daun kering", 500, "Kering").hitung_nilai(10), 5000)

    def test_bonus_anorganik_hanya_jika_bersih_dan_minimal_10_kg(self):
        bersih = SampahAnorganik("Botol plastik", 3000, "Bersih")
        campur = SampahAnorganik("Botol plastik", 3000, "Campur")
        self.assertEqual(bersih.hitung_nilai(10), 31500)
        self.assertEqual(bersih.hitung_nilai(9.9), 29700)
        self.assertEqual(campur.hitung_nilai(10), 30000)

    def test_berat_nol_minus_dan_bukan_angka_wajar_ditolak(self):
        sampah = SampahOrganik("Daun kering", 500, "Kering")
        for berat in (0, -5, float("nan"), float("inf")):
            with self.subTest(berat=berat), self.assertRaises(DataTidakValidError):
                Setoran(Nasabah("Sari"), sampah, berat)

    def test_setter_tetap_memeriksa_setelah_objek_dibuat(self):
        setoran = Setoran(Nasabah("Sari"), SampahOrganik("Daun", 500, "Kering"), 2)
        with self.assertRaises(DataTidakValidError):
            setoran.berat = -1
        self.assertEqual(setoran.berat, 2)

    def test_isian_nasabah_dan_sampah_yang_salah_ditolak(self):
        for buat in (lambda: Nasabah("   "), lambda: Nasabah("Sari", "08abc"),
                     lambda: SampahOrganik("", 500, "Kering"),
                     lambda: SampahOrganik("Daun", 0, "Kering"),
                     lambda: SampahOrganik("Daun", 500, "Bersih")):
            with self.assertRaises(DataTidakValidError):
                buat()

    def test_kondisi_tetap_diperiksa_setelah_objek_dibuat(self):
        sampah = SampahOrganik("Daun", 500, "Kering")
        with self.assertRaises(DataTidakValidError):
            sampah.kondisi = "Bersih"
        self.assertEqual(sampah.kondisi, "Kering")

    def test_setengah_rupiah_dibulatkan_ke_atas(self):
        self.assertEqual(bulatkan_rupiah(832.5), 833)
        self.assertEqual(SampahOrganik("Daun", 16675, "Kering").hitung_nilai(14.06), 234451)

    def test_str_dan_format_rupiah(self):
        setoran = Setoran(Nasabah("Sari"), SampahAnorganik("Kardus", 2000, "Campur"), 2.5)
        self.assertEqual(str(setoran), "Sari - Kardus, 2,5 kg, Rp5.000")
        self.assertEqual(format_rupiah(1234567), "Rp1.234.567")


class UjiDatabase(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.lokasi = Path(self.folder.name) / "uji.db"
        self.database = Database(self.lokasi)
        self.sari = Nasabah("Sari", "081234567890")
        self.database.tambah_nasabah(self.sari)
        self.setoran = Setoran(self.sari, SampahAnorganik("Botol plastik", 3000, "Bersih"), 10)
        self.database.tambah_setoran(self.setoran)

    def tearDown(self):
        self.database.tutup()
        self.folder.cleanup()

    def test_data_tetap_ada_setelah_database_dibuka_ulang(self):
        self.database.tutup()
        self.database = Database(self.lokasi)
        daftar_nasabah = self.database.ambil_nasabah()
        setoran = self.database.ambil_setoran(daftar_nasabah)[self.setoran.id_setoran]
        self.assertIsInstance(setoran.sampah, SampahAnorganik)
        self.assertIs(setoran.nasabah, daftar_nasabah[self.sari.id_nasabah])
        self.assertEqual(setoran.nilai, 31500)

    def test_ubah_setoran_bisa_berganti_kategori(self):
        baru = Setoran(self.sari, SampahOrganik("Sisa sayur", 500, "Basah"), 10,
                       self.setoran.tanggal, self.setoran.id_setoran)
        self.database.ubah_setoran(baru)
        daftar = self.database.ambil_setoran(self.database.ambil_nasabah())
        self.assertEqual(len(daftar), 1)
        self.assertEqual(daftar[self.setoran.id_setoran].nilai, 4500)

    def test_ubah_nasabah(self):
        self.sari.nama = "Sari Dewi"
        self.database.ubah_nasabah(self.sari)
        self.assertEqual(self.database.ambil_nasabah()[self.sari.id_nasabah].nama, "Sari Dewi")

    def test_nasabah_dengan_setoran_tidak_bisa_dihapus(self):
        with self.assertRaises(NasabahPunyaSetoranError):
            self.database.hapus_nasabah(self.sari)
        self.database.hapus_setoran(self.setoran)
        self.database.hapus_nasabah(self.sari)
        self.assertEqual(self.database.ambil_nasabah(), {})


if __name__ == "__main__":
    unittest.main()

"""Class entitas SABI ALAM: Nasabah, Sampah beserta turunannya, dan Setoran."""

import math
from abc import ABC, abstractmethod
from datetime import date

from exceptions import DataTidakValidError


def format_rupiah(angka):
    """Mengubah 31500 menjadi 'Rp31.500'."""
    return f"Rp{angka:,.0f}".replace(",", ".")


def format_berat(angka):
    """Mengubah 2.5 menjadi '2,5' dan 10.0 menjadi '10'."""
    return f"{angka:.2f}".rstrip("0").rstrip(".").replace(".", ",")


def bulatkan_rupiah(nilai):
    """Membulatkan ke rupiah terdekat; tepat 0,5 selalu naik.

    round() bawaan Python membulatkan 0,5 ke angka genap, sehingga bisa selisih Rp1.
    """
    return math.floor(round(nilai, 4) + 0.5)


def _wajib_diisi(teks, nama_isian):
    teks = str(teks).strip()
    if not teks:
        raise DataTidakValidError(f"{nama_isian} tidak boleh kosong.")
    return teks


def _wajib_positif(angka, nama_isian):
    if not math.isfinite(angka) or angka <= 0:
        raise DataTidakValidError(f"{nama_isian} harus lebih dari 0.")
    return angka


class Nasabah:
    """Orang yang menyetorkan sampah."""

    def __init__(self, nama, no_hp="", id_nasabah=None):
        self.id_nasabah = id_nasabah
        self.nama = nama
        self.no_hp = no_hp

    @property
    def nama(self):
        return self.__nama

    @nama.setter
    def nama(self, nilai):
        self.__nama = _wajib_diisi(nilai, "Nama nasabah")

    @property
    def no_hp(self):
        return self.__no_hp

    @no_hp.setter
    def no_hp(self, nilai):
        nilai = str(nilai).strip()
        if nilai and not (nilai.isdigit() and 9 <= len(nilai) <= 15):
            raise DataTidakValidError("Nomor HP harus berupa 9 sampai 15 angka.")
        self.__no_hp = nilai

    def __str__(self):
        return self.nama


class Sampah(ABC):
    """Kelas induk abstrak. Setiap jenis sampah wajib punya cara hitung sendiri."""

    KATEGORI = ""
    PILIHAN_KONDISI = ()

    def __init__(self, nama, harga_per_kg):
        self.nama = nama
        self.harga_per_kg = harga_per_kg

    @property
    def nama(self):
        return self.__nama

    @nama.setter
    def nama(self, nilai):
        self.__nama = _wajib_diisi(nilai, "Jenis sampah")

    @property
    def harga_per_kg(self):
        return self.__harga_per_kg

    @harga_per_kg.setter
    def harga_per_kg(self, nilai):
        self.__harga_per_kg = _wajib_positif(nilai, "Harga per kg")

    @property
    def kondisi(self):
        return self.__kondisi

    @kondisi.setter
    def kondisi(self, nilai):
        # Pilihan yang sah ditentukan oleh subclass.
        if nilai not in self.PILIHAN_KONDISI:
            pilihan = " atau ".join(self.PILIHAN_KONDISI)
            raise DataTidakValidError(f"Kondisi {self.KATEGORI.lower()} harus {pilihan}.")
        self.__kondisi = nilai

    @abstractmethod
    def hitung_nilai(self, berat):
        """Mengembalikan nilai setoran dalam rupiah."""

    @abstractmethod
    def jelaskan_aturan(self, berat):
        """Mengembalikan alasan nilai tersebut, untuk ditampilkan ke petugas."""

    def __str__(self):
        return f"{self.nama} ({self.KATEGORI}, {self.kondisi})"


class SampahOrganik(Sampah):
    """Sampah basah dipotong karena sebagian beratnya adalah air."""

    KATEGORI = "Organik"
    PILIHAN_KONDISI = ("Kering", "Basah")
    POTONGAN_BASAH = 0.10

    def __init__(self, nama, harga_per_kg, kondisi):
        super().__init__(nama, harga_per_kg)
        self.kondisi = kondisi

    def hitung_nilai(self, berat):
        nilai = berat * self.harga_per_kg
        if self.kondisi == "Basah":
            nilai -= nilai * self.POTONGAN_BASAH
        return bulatkan_rupiah(nilai)

    def jelaskan_aturan(self, berat):
        if self.kondisi == "Basah":
            return f"Dipotong {self.POTONGAN_BASAH:.0%} karena basah"
        return "Kering, tanpa potongan"


class SampahAnorganik(Sampah):
    """Sampah bersih dalam jumlah besar mendapat bonus."""

    KATEGORI = "Anorganik"
    PILIHAN_KONDISI = ("Bersih", "Campur")
    BERAT_MINIMAL_BONUS = 10
    BONUS_BERSIH = 0.05

    def __init__(self, nama, harga_per_kg, kondisi):
        super().__init__(nama, harga_per_kg)
        self.kondisi = kondisi

    def _dapat_bonus(self, berat):
        return self.kondisi == "Bersih" and berat >= self.BERAT_MINIMAL_BONUS

    def hitung_nilai(self, berat):
        nilai = berat * self.harga_per_kg
        if self._dapat_bonus(berat):
            nilai += nilai * self.BONUS_BERSIH
        return bulatkan_rupiah(nilai)

    def jelaskan_aturan(self, berat):
        if self._dapat_bonus(berat):
            return f"Mendapat bonus {self.BONUS_BERSIH:.0%} sampah bersih"
        return f"Bonus {self.BONUS_BERSIH:.0%} jika bersih, minimal {self.BERAT_MINIMAL_BONUS} kg"


# Menentukan class yang dipakai berdasarkan teks kategori dari form atau database.
KELAS_SAMPAH = {kelas.KATEGORI: kelas for kelas in (SampahOrganik, SampahAnorganik)}


def buat_sampah(kategori, nama, harga_per_kg, kondisi):
    """Membuat objek SampahOrganik atau SampahAnorganik sesuai kategori."""
    if kategori not in KELAS_SAMPAH:
        raise DataTidakValidError("Pilih kategori organik atau anorganik.")
    return KELAS_SAMPAH[kategori](nama, harga_per_kg, kondisi)


class Setoran:
    """Satu transaksi: siapa menyetor sampah apa, dan seberapa berat."""

    def __init__(self, nasabah, sampah, berat, tanggal=None, id_setoran=None):
        self.id_setoran = id_setoran
        self.nasabah = nasabah
        self.sampah = sampah
        self.berat = berat
        self.tanggal = tanggal or date.today().isoformat()

    @property
    def berat(self):
        return self.__berat

    @berat.setter
    def berat(self, nilai):
        self.__berat = _wajib_positif(nilai, "Berat")

    @property
    def nilai(self):
        # Polymorphism: rumus yang berjalan mengikuti jenis objek sampah.
        return self.sampah.hitung_nilai(self.berat)

    def __str__(self):
        return (f"{self.nasabah} - {self.sampah.nama}, "
                f"{format_berat(self.berat)} kg, {format_rupiah(self.nilai)}")

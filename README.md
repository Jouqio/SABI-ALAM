<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/logo_sidebar.png">
  <img src="assets/logo_resmi.png" alt="Logo SABI ALAM" width="260">
</picture>

### Kelola dengan Bijak, Lestarikan Alam.

Aplikasi desktop untuk mencatat setoran bank sampah dan menghitung nilainya secara otomatis.

![Python](https://img.shields.io/badge/Python-3-2E7D32?style=flat-square&logo=python&logoColor=white)
![Tkinter](https://img.shields.io/badge/GUI-Tkinter-174A2C?style=flat-square)
![SQLite](https://img.shields.io/badge/Database-SQLite-7CB342?style=flat-square&logo=sqlite&logoColor=white)

</div>

![Dashboard SABI ALAM](assets/tampilan_dashboard.png)

## Fitur

- **Dashboard:** ringkasan nasabah, berat, nilai, dan komposisi sampah
- **Nasabah:** kelola, cari, dan saring data beserta total tabungan
- **Setoran:** catat transaksi dengan nilai yang dihitung saat diketik

## Aturan Nilai

| Kategori | Kondisi | Perhitungan |
|---|---|---|
| Organik | Kering | Berat × harga |
| Organik | Basah | Berat × harga, dipotong 10% |
| Anorganik | Campur | Berat × harga |
| Anorganik | Bersih, minimal 10 kg | Berat × harga, bonus 5% |

Anorganik bersih di bawah 10 kg dihitung tanpa bonus.

## Menjalankan

Hanya memakai pustaka bawaan Python, tanpa instalasi tambahan.

```bash
git clone https://github.com/Jouqio/SABI-ALAM.git
cd SABI-ALAM
python main.py
```

## Penerapan OOP

| Konsep | Implementasi |
|---|---|
| Abstraction | `Sampah` sebagai Abstract Base Class |
| Inheritance | `SampahOrganik` dan `SampahAnorganik` |
| Polymorphism | `hitung_nilai()` berbeda di tiap subclass |
| Encapsulation | Atribut private dengan validasi `@property` |
| Collections | Dictionary berisi objek `Nasabah` dan `Setoran` |
| Exception | `DataTidakValidError` dan `NasabahPunyaSetoranError` |

## Struktur

```text
main.py          Jendela utama dan halaman
models.py        Class entitas dan aturan nilai
database.py      Koneksi SQLite dan CRUD
exceptions.py    Custom exception
komponen.py      Komponen tampilan
test_*.py        Pengujian otomatis
```

Jalankan pengujian dengan `python -m unittest -v`.

---

<div align="center">

**Syauqi Nuzul Abdi** · 202512042<br>
UAS Pemrograman Berorientasi Objek · Teknik Informatika<br>
Sekolah Tinggi Teknologi Bontang

<sub>Nama dan nomor HP di database contoh adalah fiktif.</sub>

</div>
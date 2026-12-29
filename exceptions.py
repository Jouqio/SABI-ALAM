"""Custom exception untuk aturan bisnis SABI ALAM."""


class SabiAlamError(Exception):
    """Induk semua kesalahan yang dikenali aplikasi."""


class DataTidakValidError(SabiAlamError):
    """Isian pengguna melanggar aturan, misalnya nama kosong atau berat minus."""


class NasabahPunyaSetoranError(SabiAlamError):
    """Nasabah tidak boleh dihapus selama masih memiliki setoran."""

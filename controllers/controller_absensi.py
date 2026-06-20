"""Controller untuk operasi absensi mahasiswa."""

from models.model_absensi import Absensi


class AbsensiController:
    """Menangani check-in / check-out / riwayat mahasiswa."""

    @staticmethod
    def check_in(user_id, status="hadir", keterangan=""):
        if status in ("izin", "sakit") and not keterangan.strip():
            return False, "Mohon isi keterangan untuk izin/sakit."
        return Absensi.check_in(user_id, status, keterangan.strip())

    @staticmethod
    def check_out(user_id):
        return Absensi.check_out(user_id)

    @staticmethod
    def get_today(user_id):
        return Absensi.get_today(user_id)

    @staticmethod
    def get_history(user_id, limit=60):
        return Absensi.get_history(user_id, limit)

    @staticmethod
    def get_summary(user_id):
        return Absensi.count_by_status(user_id)

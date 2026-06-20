"""Controller untuk laporan / rekap (sisi dosen)."""

import csv
from datetime import datetime

from models.model_absensi import Absensi
from models.model_users import User


class ReportController:
    """Menangani rekap dan laporan kehadiran."""

    @staticmethod
    def today_stats():
        return Absensi.stats_today()

    @staticmethod
    def overall_summary():
        return Absensi.count_by_status(None)

    @staticmethod
    def by_date(tanggal):
        return Absensi.get_by_date(tanggal)

    @staticmethod
    def all_records(limit=200):
        return Absensi.get_all(limit)

    @staticmethod
    def list_mahasiswa():
        return User.get_all_mahasiswa()

    @staticmethod
    def export_csv(filepath, records):
        """Tulis daftar record absensi ke file CSV."""
        fields = ["tanggal", "nama", "username", "status",
                  "jam_masuk", "jam_pulang", "keterangan"]
        with open(filepath, "w", newline="", encoding="utf-8") as fp:
            writer = csv.DictWriter(fp, fieldnames=fields, extrasaction="ignore")
            writer.writeheader()
            for r in records:
                writer.writerow(r)
        return True, f"Laporan diekspor ke {filepath}"

    @staticmethod
    def today_str():
        return datetime.now().strftime("%Y-%m-%d")

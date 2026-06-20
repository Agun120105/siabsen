"""
Model untuk data Absensi (kehadiran).

Semua akses ke tabel `absensi` dilakukan lewat kelas ini.
"""

from datetime import datetime
from database import get_connection


class Absensi:
    """Model untuk Absensi."""

    # ------------------------------------------------------------------ #
    #  Operasi mahasiswa
    # ------------------------------------------------------------------ #
    @staticmethod
    def check_in(user_id, status="hadir", keterangan=""):
        """Catat jam masuk untuk hari ini.

        Mengembalikan (ok: bool, message: str).
        """
        today = datetime.now().strftime("%Y-%m-%d")
        now = datetime.now().strftime("%H:%M:%S")

        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM absensi WHERE user_id = ? AND tanggal = ?",
            (user_id, today),
        )
        existing = cursor.fetchone()

        if existing:
            conn.close()
            return False, "Anda sudah melakukan absensi masuk hari ini."

        jam_masuk = now if status == "hadir" else None
        cursor.execute(
            """
            INSERT INTO absensi (user_id, tanggal, jam_masuk, status, keterangan)
            VALUES (?, ?, ?, ?, ?)
            """,
            (user_id, today, jam_masuk, status, keterangan),
        )
        conn.commit()
        conn.close()

        if status == "hadir":
            return True, f"Absensi masuk berhasil pada {now[:5]}."
        return True, f"Pengajuan '{status}' berhasil dicatat."

    @staticmethod
    def check_out(user_id):
        """Catat jam pulang untuk absensi hari ini."""
        today = datetime.now().strftime("%Y-%m-%d")
        now = datetime.now().strftime("%H:%M:%S")

        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM absensi WHERE user_id = ? AND tanggal = ?",
            (user_id, today),
        )
        row = cursor.fetchone()

        if not row:
            conn.close()
            return False, "Anda belum melakukan absensi masuk hari ini."
        if row["status"] != "hadir":
            conn.close()
            return False, "Status hari ini bukan 'hadir', tidak ada jam pulang."
        if row["jam_pulang"]:
            conn.close()
            return False, "Anda sudah melakukan absensi pulang hari ini."

        cursor.execute(
            "UPDATE absensi SET jam_pulang = ? WHERE id = ?",
            (now, row["id"]),
        )
        conn.commit()
        conn.close()
        return True, f"Absensi pulang berhasil pada {now[:5]}."

    @staticmethod
    def get_today(user_id):
        """Ambil absensi user_id untuk hari ini (dict / None)."""
        today = datetime.now().strftime("%Y-%m-%d")
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM absensi WHERE user_id = ? AND tanggal = ?",
            (user_id, today),
        )
        row = cursor.fetchone()
        conn.close()
        return dict(row) if row else None

    @staticmethod
    def get_history(user_id, limit=60):
        """Riwayat absensi seorang user, terbaru dulu."""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT * FROM absensi
            WHERE user_id = ?
            ORDER BY tanggal DESC
            LIMIT ?
            """,
            (user_id, limit),
        )
        rows = cursor.fetchall()
        conn.close()
        return [dict(r) for r in rows]

    # ------------------------------------------------------------------ #
    #  Operasi dosen / laporan
    # ------------------------------------------------------------------ #
    @staticmethod
    def get_by_date(tanggal):
        """Semua absensi pada tanggal tertentu, gabung nama mahasiswa."""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT a.*, u.nama, u.username
            FROM absensi a
            JOIN users u ON u.id = a.user_id
            WHERE a.tanggal = ?
            ORDER BY u.nama
            """,
            (tanggal,),
        )
        rows = cursor.fetchall()
        conn.close()
        return [dict(r) for r in rows]

    @staticmethod
    def get_all(limit=200):
        """Semua absensi (untuk laporan), gabung nama."""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT a.*, u.nama, u.username
            FROM absensi a
            JOIN users u ON u.id = a.user_id
            ORDER BY a.tanggal DESC, u.nama
            LIMIT ?
            """,
            (limit,),
        )
        rows = cursor.fetchall()
        conn.close()
        return [dict(r) for r in rows]

    @staticmethod
    def count_by_status(user_id=None):
        """Hitung jumlah tiap status. Jika user_id None -> seluruh data."""
        conn = get_connection()
        cursor = conn.cursor()
        if user_id is None:
            cursor.execute(
                "SELECT status, COUNT(*) AS n FROM absensi GROUP BY status"
            )
        else:
            cursor.execute(
                "SELECT status, COUNT(*) AS n FROM absensi WHERE user_id = ? GROUP BY status",
                (user_id,),
            )
        result = {"hadir": 0, "izin": 0, "sakit": 0, "alpha": 0}
        for row in cursor.fetchall():
            result[row["status"]] = row["n"]
        conn.close()
        return result

    @staticmethod
    def stats_today():
        """Ringkasan kehadiran hari ini untuk dashboard dosen."""
        today = datetime.now().strftime("%Y-%m-%d")
        conn = get_connection()
        cursor = conn.cursor()

        # total mahasiswa
        cursor.execute("SELECT COUNT(*) AS n FROM users WHERE role = 'mahasiswa'")
        total_mhs = cursor.fetchone()["n"]

        cursor.execute(
            """
            SELECT status, COUNT(*) AS n FROM absensi
            WHERE tanggal = ? GROUP BY status
            """,
            (today,),
        )
        counts = {"hadir": 0, "izin": 0, "sakit": 0, "alpha": 0}
        for row in cursor.fetchall():
            counts[row["status"]] = row["n"]
        conn.close()

        sudah_absen = sum(counts.values())
        counts["total_mahasiswa"] = total_mhs
        counts["belum_absen"] = max(total_mhs - sudah_absen, 0)
        return counts

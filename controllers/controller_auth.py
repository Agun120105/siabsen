"""Controller untuk autentikasi."""

from models.model_users import User


class AuthController:
    """Menangani proses login."""

    @staticmethod
    def login(username, password):
        """Validasi & login.

        Mengembalikan (user_dict | None, message).
        """
        username = (username or "").strip()
        password = (password or "").strip()

        if not username or not password:
            return None, "Username dan password wajib diisi."

        user = User.login(username, password)
        if user is None:
            return None, "Username atau password salah."

        return user, f"Selamat datang, {user['nama']}!"

"""View Login — tampilan modern dua panel."""

import tkinter as tk
from tkinter import messagebox

from controllers.controller_auth import AuthController
from views.theme import (Color, Font, primary_button, style_entry,
                         center_window)


class LoginView:
    """Halaman login dengan panel brand + form."""

    def __init__(self, root, on_success):
        self.root = root
        self.on_success = on_success

        self.root.title("SiAbsen — Sistem Absensi")
        self.root.configure(bg=Color.BG)
        center_window(self.root, 940, 600)

        self._build()

    # ------------------------------------------------------------------ #
    def _build(self):
        container = tk.Frame(self.root, bg=Color.CARD)
        container.place(relx=0.5, rely=0.5, anchor="center",
                        width=860, height=520)
        container.config(highlightbackground=Color.BORDER, highlightthickness=1)

        self._build_brand(container)
        self._build_form(container)

    # -- left brand panel ---------------------------------------------- #
    def _build_brand(self, parent):
        panel = tk.Frame(parent, bg=Color.SIDEBAR, width=360, height=520)
        panel.pack(side="left", fill="y")
        panel.pack_propagate(False)

        # thin neon accent strip on the far left edge
        tk.Frame(panel, bg=Color.PRIMARY, width=4).pack(side="left", fill="y")

        inner = tk.Frame(panel, bg=Color.SIDEBAR)
        inner.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(inner, text="📋", font=(Font.DISPLAY[0], 56),
                 bg=Color.SIDEBAR, fg=Color.GLOW).pack(pady=(0, 10))
        tk.Label(inner, text="SiAbsen", font=Font.DISPLAY,
                 bg=Color.SIDEBAR, fg="white").pack()
        # glowing divider
        tk.Frame(inner, bg=Color.PRIMARY, height=2, width=60).pack(pady=12)
        tk.Label(inner, text="Sistem Informasi Absensi\nMahasiswa & Dosen",
                 font=Font.BODY, bg=Color.SIDEBAR, fg=Color.TEXT_MUTED,
                 justify="center").pack()

        tk.Label(panel, text="© 2026  •  Politeknik Digital",
                 font=Font.SMALL, bg=Color.SIDEBAR, fg=Color.TEXT_MUTED).pack(
            side="bottom", pady=18)

    # -- right form panel ---------------------------------------------- #
    def _build_form(self, parent):
        panel = tk.Frame(parent, bg=Color.CARD)
        panel.pack(side="left", fill="both", expand=True)

        form = tk.Frame(panel, bg=Color.CARD)
        form.place(relx=0.5, rely=0.5, anchor="center", width=320)

        tk.Label(form, text="Masuk", font=Font.H1,
                 bg=Color.CARD, fg=Color.TEXT).pack(anchor="w")
        tk.Label(form, text="Silakan masuk untuk melanjutkan",
                 font=Font.BODY, bg=Color.CARD, fg=Color.TEXT_MUTED).pack(
            anchor="w", pady=(2, 24))

        # Username
        tk.Label(form, text="USERNAME", font=Font.SMALL,
                 bg=Color.CARD, fg=Color.TEXT_MUTED).pack(anchor="w")
        self.entry_user = tk.Entry(form)
        style_entry(self.entry_user, placeholder="Masukkan username")
        self.entry_user.pack(fill="x", ipady=8, pady=(4, 16))

        # Password
        tk.Label(form, text="PASSWORD", font=Font.SMALL,
                 bg=Color.CARD, fg=Color.TEXT_MUTED).pack(anchor="w")
        self.entry_pass = tk.Entry(form)
        style_entry(self.entry_pass)
        self.entry_pass.pack(fill="x", ipady=8, pady=(4, 6))
        # placeholder for password handled manually so we can toggle show=*
        self._setup_password_placeholder()

        # show password toggle
        self.show_var = tk.BooleanVar(value=False)
        tk.Checkbutton(form, text="Tampilkan password", variable=self.show_var,
                       command=self._toggle_password, bg=Color.CARD,
                       fg=Color.TEXT_MUTED, font=Font.SMALL,
                       activebackground=Color.CARD, selectcolor=Color.CARD,
                       bd=0, highlightthickness=0, cursor="hand2").pack(
            anchor="w", pady=(0, 18))

        btn = primary_button(form, "Masuk", self._do_login)
        btn.pack(fill="x", ipady=4)

        # hint
        hint = tk.Frame(form, bg=Color.PRIMARY_LIGHT)
        hint.pack(fill="x", pady=(22, 0))
        tk.Label(hint, text="Akun demo", font=Font.SMALL,
                 bg=Color.PRIMARY_LIGHT, fg=Color.PRIMARY).pack(
            anchor="w", padx=12, pady=(8, 0))
        tk.Label(hint,
                 text="dosen1 / 123456    •    mahasiswa1 / 123456",
                 font=Font.SMALL, bg=Color.PRIMARY_LIGHT,
                 fg=Color.TEXT_MUTED).pack(anchor="w", padx=12, pady=(0, 8))

        # keyboard convenience
        self.entry_user.bind("<Return>", lambda e: self.entry_pass.focus_set())
        self.entry_pass.bind("<Return>", lambda e: self._do_login())
        self.entry_user.focus_set()

    # ------------------------------------------------------------------ #
    def _setup_password_placeholder(self):
        self._pw_placeholder = "Masukkan password"
        self._pw_empty = True

        def on_in(_):
            if self._pw_empty:
                self.entry_pass.delete(0, "end")
                self.entry_pass.config(fg=Color.TEXT, show="*"
                                       if not self.show_var.get() else "")
                self._pw_empty = False

        def on_out(_):
            if not self.entry_pass.get():
                self._pw_empty = True
                self.entry_pass.config(show="", fg=Color.TEXT_MUTED)
                self.entry_pass.insert(0, self._pw_placeholder)

        self.entry_pass.config(fg=Color.TEXT_MUTED, show="")
        self.entry_pass.insert(0, self._pw_placeholder)
        self.entry_pass.bind("<FocusIn>", on_in)
        self.entry_pass.bind("<FocusOut>", on_out)

    def _toggle_password(self):
        if self._pw_empty:
            return
        self.entry_pass.config(show="" if self.show_var.get() else "*")

    def _get_password(self):
        return "" if self._pw_empty else self.entry_pass.get()

    # ------------------------------------------------------------------ #
    def _do_login(self):
        username = "" if getattr(self.entry_user, "_is_placeholder", lambda: False)() \
            else self.entry_user.get()
        password = self._get_password()

        user, msg = AuthController.login(username, password)
        if user is None:
            messagebox.showerror("Login gagal", msg)
            return
        self.on_success(user)

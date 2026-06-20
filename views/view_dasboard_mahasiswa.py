"""Dashboard Mahasiswa — absen masuk/pulang & riwayat."""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

from controllers.controller_absensi import AbsensiController
from views.theme import (Color, Font, primary_button, ghost_button,
                         HoverButton, center_window, STATUS_COLORS)
from views.charts import donut_chart


HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
BULAN = ["", "Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli",
         "Agustus", "September", "Oktober", "November", "Desember"]


def tanggal_indo(dt):
    return f"{HARI[dt.weekday()]}, {dt.day} {BULAN[dt.month]} {dt.year}"


class MahasiswaDashboard:
    """Tampilan utama untuk mahasiswa."""

    def __init__(self, root, user, on_logout):
        self.root = root
        self.user = user
        self.on_logout = on_logout
        self._clock_job = None

        self.root.title("SiAbsen — Dashboard Mahasiswa")
        self.root.configure(bg=Color.BG)
        center_window(self.root, 1080, 680)

        self._build_layout()
        self.show_beranda()

    # ------------------------------------------------------------------ #
    #  Layout: sidebar + content
    # ------------------------------------------------------------------ #
    def _build_layout(self):
        self.sidebar = tk.Frame(self.root, bg=Color.SIDEBAR, width=240)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)
        self._build_sidebar()

        self.content = tk.Frame(self.root, bg=Color.BG)
        self.content.pack(side="left", fill="both", expand=True)

    def _build_sidebar(self):
        # brand
        brand = tk.Frame(self.sidebar, bg=Color.SIDEBAR)
        brand.pack(fill="x", pady=(26, 30), padx=22)
        tk.Label(brand, text="📋  SiAbsen", font=Font.H2,
                 bg=Color.SIDEBAR, fg="white").pack(anchor="w")
        tk.Label(brand, text="Portal Mahasiswa", font=Font.SMALL,
                 bg=Color.SIDEBAR, fg="#94A3B8").pack(anchor="w", pady=(2, 0))

        # nav buttons
        self.nav_buttons = {}
        for key, label, icon in [("beranda", "Beranda", "🏠"),
                                  ("riwayat", "Riwayat Absensi", "🗂️")]:
            b = tk.Button(self.sidebar, text=f"   {icon}   {label}",
                          font=Font.BODY_BOLD, anchor="w", bd=0,
                          bg=Color.SIDEBAR, fg=Color.TEXT_ON_DARK,
                          activebackground=Color.SIDEBAR_HOVER,
                          activeforeground="white", cursor="hand2",
                          padx=20, pady=12,
                          command=lambda k=key: self._navigate(k))
            b.pack(fill="x", padx=12, pady=2)
            self.nav_buttons[key] = b

        # user card + logout at bottom
        bottom = tk.Frame(self.sidebar, bg=Color.SIDEBAR)
        bottom.pack(side="bottom", fill="x", padx=16, pady=20)

        ucard = tk.Frame(bottom, bg=Color.SIDEBAR_HOVER)
        ucard.pack(fill="x", pady=(0, 12))
        initial = self.user["nama"][0].upper()
        tk.Label(ucard, text=f" {initial} ", font=Font.H2, bg=Color.PRIMARY,
                 fg="white").pack(side="left", padx=10, pady=10)
        info = tk.Frame(ucard, bg=Color.SIDEBAR_HOVER)
        info.pack(side="left", pady=10)
        tk.Label(info, text=self.user["nama"], font=Font.SMALL,
                 bg=Color.SIDEBAR_HOVER, fg="white").pack(anchor="w")
        tk.Label(info, text="Mahasiswa", font=Font.SMALL,
                 bg=Color.SIDEBAR_HOVER, fg="#94A3B8").pack(anchor="w")

        HoverButton(bottom, Color.SIDEBAR_HOVER, Color.DANGER,
                    fg="white", text="⏏  Keluar",
                    command=self._logout).pack(fill="x")

    def _navigate(self, key):
        for k, b in self.nav_buttons.items():
            active = (k == key)
            b.config(bg=Color.PRIMARY if active else Color.SIDEBAR,
                     fg="white" if active else Color.TEXT_ON_DARK)
        if key == "beranda":
            self.show_beranda()
        else:
            self.show_riwayat()

    def _clear_content(self):
        if self._clock_job:
            self.root.after_cancel(self._clock_job)
            self._clock_job = None
        for w in self.content.winfo_children():
            w.destroy()

    # ------------------------------------------------------------------ #
    #  Page: Beranda
    # ------------------------------------------------------------------ #
    def show_beranda(self):
        self._clear_content()
        self.nav_buttons["beranda"].config(bg=Color.PRIMARY, fg="white")
        self.nav_buttons["riwayat"].config(bg=Color.SIDEBAR,
                                            fg=Color.TEXT_ON_DARK)

        wrap = tk.Frame(self.content, bg=Color.BG)
        wrap.pack(fill="both", expand=True, padx=36, pady=28)

        # greeting
        hour = datetime.now().hour
        salam = ("Selamat pagi" if hour < 11 else
                 "Selamat siang" if hour < 15 else
                 "Selamat sore" if hour < 19 else "Selamat malam")
        tk.Label(wrap, text=f"{salam}, {self.user['nama'].split()[0]} 👋",
                 font=Font.H1, bg=Color.BG, fg=Color.TEXT).pack(anchor="w")
        tk.Label(wrap, text=tanggal_indo(datetime.now()),
                 font=Font.BODY, bg=Color.BG, fg=Color.TEXT_MUTED).pack(
            anchor="w", pady=(2, 22))

        body = tk.Frame(wrap, bg=Color.BG)
        body.pack(fill="both", expand=True)

        self._build_clock_card(body)
        self._build_summary(body)

    def _build_clock_card(self, parent):
        card = tk.Frame(parent, bg=Color.CARD, highlightbackground=Color.BORDER,
                        highlightthickness=1)
        card.pack(side="left", fill="both", expand=True, padx=(0, 18))

        inner = tk.Frame(card, bg=Color.CARD)
        inner.pack(expand=True, pady=30, padx=30, fill="x")

        self.clock_lbl = tk.Label(inner, text="", font=(Font.DISPLAY[0], 46, "bold"),
                                  bg=Color.CARD, fg=Color.PRIMARY)
        self.clock_lbl.pack()
        tk.Label(inner, text="Waktu sekarang", font=Font.SMALL,
                 bg=Color.CARD, fg=Color.TEXT_MUTED).pack(pady=(0, 18))

        # today's status line
        self.status_frame = tk.Frame(inner, bg=Color.CARD)
        self.status_frame.pack(fill="x", pady=(0, 16))

        # action buttons
        self.action_frame = tk.Frame(inner, bg=Color.CARD)
        self.action_frame.pack(fill="x")

        self._tick_clock()
        self._render_today()

    def _tick_clock(self):
        self.clock_lbl.config(text=datetime.now().strftime("%H:%M:%S"))
        self._clock_job = self.root.after(1000, self._tick_clock)

    def _render_today(self):
        for w in self.status_frame.winfo_children():
            w.destroy()
        for w in self.action_frame.winfo_children():
            w.destroy()

        today = AbsensiController.get_today(self.user["id"])

        if today is None:
            # not yet absen — offer hadir / izin / sakit
            tk.Label(self.status_frame, text="Anda belum melakukan absensi hari ini.",
                     font=Font.BODY, bg=Color.CARD, fg=Color.TEXT_MUTED).pack()

            primary_button(self.action_frame, "✓  Absen Masuk (Hadir)",
                           lambda: self._check_in("hadir")).pack(fill="x", pady=(0, 8), ipady=4)

            row = tk.Frame(self.action_frame, bg=Color.CARD)
            row.pack(fill="x")
            HoverButton(row, Color.WARNING, "#D97706", fg="white", text="Izin",
                        command=lambda: self._ajukan("izin")).pack(
                side="left", expand=True, fill="x", padx=(0, 4), ipady=2)
            HoverButton(row, Color.INFO, "#2563EB", fg="white", text="Sakit",
                        command=lambda: self._ajukan("sakit")).pack(
                side="left", expand=True, fill="x", padx=(4, 0), ipady=2)
            return

        status = today["status"]
        fg, bg, label = STATUS_COLORS.get(status, (Color.TEXT_MUTED, Color.BG, status))
        badge = tk.Label(self.status_frame, text=f"  Status hari ini: {label}  ",
                         bg=bg, fg=fg, font=Font.BODY_BOLD, pady=6)
        badge.pack()

        if status == "hadir":
            times = tk.Frame(self.action_frame, bg=Color.CARD)
            times.pack(fill="x", pady=(0, 12))
            self._time_box(times, "Jam Masuk",
                           (today["jam_masuk"] or "--:--")[:5], Color.SUCCESS)
            self._time_box(times, "Jam Pulang",
                           (today["jam_pulang"] or "--:--")[:5], Color.PRIMARY)

            if not today["jam_pulang"]:
                primary_button(self.action_frame, "⏏  Absen Pulang",
                               self._check_out).pack(fill="x", ipady=4)
            else:
                tk.Label(self.action_frame,
                         text="✓ Absensi hari ini sudah lengkap. Sampai jumpa!",
                         font=Font.BODY, bg=Color.CARD,
                         fg=Color.SUCCESS).pack(pady=4)
        else:
            ket = today["keterangan"] or "-"
            tk.Label(self.action_frame, text=f"Keterangan: {ket}",
                     font=Font.BODY, bg=Color.CARD, fg=Color.TEXT_MUTED,
                     wraplength=320).pack(pady=4)

    def _time_box(self, parent, title, value, color):
        box = tk.Frame(parent, bg=Color.BG)
        box.pack(side="left", expand=True, fill="x", padx=4)
        tk.Label(box, text=title, font=Font.SMALL, bg=Color.BG,
                 fg=Color.TEXT_MUTED).pack(pady=(8, 0))
        tk.Label(box, text=value, font=Font.H1, bg=Color.BG,
                 fg=color).pack(pady=(0, 8))

    def _build_summary(self, parent):
        side = tk.Frame(parent, bg=Color.BG, width=320)
        side.pack(side="left", fill="y")
        side.pack_propagate(False)

        tk.Label(side, text="Rekap Kehadiran", font=Font.H3,
                 bg=Color.BG, fg=Color.TEXT).pack(anchor="w", pady=(0, 12))

        summary = AbsensiController.get_summary(self.user["id"])

        # diagram donut distribusi status mahasiswa ini
        chart_card = tk.Frame(side, bg=Color.CARD,
                              highlightbackground=Color.BORDER,
                              highlightthickness=1)
        chart_card.pack(fill="x", pady=(0, 12))
        segments = [
            ("Hadir", summary["hadir"], Color.SUCCESS),
            ("Izin", summary["izin"], Color.WARNING),
            ("Sakit", summary["sakit"], Color.INFO),
            ("Alpha", summary["alpha"], Color.DANGER),
        ]
        total = sum(v for _, v, _ in segments)
        donut_chart(chart_card, segments, size=200, center_value=total,
                    center_label="Total Absen").pack(pady=14)

        for status in ("hadir", "izin", "sakit", "alpha"):
            fg, bg, label = STATUS_COLORS[status]
            row = tk.Frame(side, bg=Color.CARD, highlightbackground=Color.BORDER,
                           highlightthickness=1)
            row.pack(fill="x", pady=5)
            tk.Label(row, text="  ", bg=fg).pack(side="left", fill="y")
            tk.Label(row, text=f"  {label}", font=Font.BODY,
                     bg=Color.CARD, fg=Color.TEXT).pack(side="left", pady=14)
            tk.Label(row, text=f"{summary[status]}  ", font=Font.H2,
                     bg=Color.CARD, fg=fg).pack(side="right", padx=10)

    # ------------------------------------------------------------------ #
    #  Page: Riwayat
    # ------------------------------------------------------------------ #
    def show_riwayat(self):
        self._clear_content()
        self.nav_buttons["riwayat"].config(bg=Color.PRIMARY, fg="white")
        self.nav_buttons["beranda"].config(bg=Color.SIDEBAR,
                                            fg=Color.TEXT_ON_DARK)

        wrap = tk.Frame(self.content, bg=Color.BG)
        wrap.pack(fill="both", expand=True, padx=36, pady=28)

        tk.Label(wrap, text="Riwayat Absensi", font=Font.H1,
                 bg=Color.BG, fg=Color.TEXT).pack(anchor="w")
        tk.Label(wrap, text="Daftar kehadiran Anda dari waktu ke waktu",
                 font=Font.BODY, bg=Color.BG, fg=Color.TEXT_MUTED).pack(
            anchor="w", pady=(2, 18))

        card = tk.Frame(wrap, bg=Color.CARD, highlightbackground=Color.BORDER,
                        highlightthickness=1)
        card.pack(fill="both", expand=True)

        records = AbsensiController.get_history(self.user["id"])
        cols = ("tanggal", "status", "masuk", "pulang", "ket")
        build_table(card, cols,
                    ("Tanggal", "Status", "Jam Masuk", "Jam Pulang", "Keterangan"),
                    (140, 110, 110, 110, 240),
                    [self._row_for(r) for r in records],
                    empty_text="Belum ada riwayat absensi.")

    def _row_for(self, r):
        _, _, label = STATUS_COLORS.get(r["status"], (None, None, r["status"]))
        return (r["tanggal"], label,
                (r["jam_masuk"] or "-")[:5] if r["jam_masuk"] else "-",
                (r["jam_pulang"] or "-")[:5] if r["jam_pulang"] else "-",
                r["keterangan"] or "-"), r["status"]

    # ------------------------------------------------------------------ #
    #  Actions
    # ------------------------------------------------------------------ #
    def _check_in(self, status):
        ok, msg = AbsensiController.check_in(self.user["id"], status)
        (messagebox.showinfo if ok else messagebox.showwarning)("Absensi", msg)
        if ok:
            self._render_today()

    def _check_out(self):
        ok, msg = AbsensiController.check_out(self.user["id"])
        (messagebox.showinfo if ok else messagebox.showwarning)("Absensi", msg)
        if ok:
            self._render_today()

    def _ajukan(self, status):
        ket = AjukanDialog(self.root, status).result
        if ket is None:
            return
        ok, msg = AbsensiController.check_in(self.user["id"], status, ket)
        (messagebox.showinfo if ok else messagebox.showwarning)("Absensi", msg)
        if ok:
            self._render_today()

    def _logout(self):
        if messagebox.askyesno("Keluar", "Yakin ingin keluar dari aplikasi?"):
            if self._clock_job:
                self.root.after_cancel(self._clock_job)
            self.on_logout()


# --------------------------------------------------------------------------- #
#  Shared helpers
# --------------------------------------------------------------------------- #
def build_table(parent, cols, headings, widths, rows, empty_text="Tidak ada data."):
    """Render a styled ttk.Treeview. `rows` items are (values_tuple, status)."""
    style = ttk.Style()
    style.theme_use("clam")
    style.configure("Modern.Treeview", font=Font.BODY, rowheight=38,
                    background=Color.CARD, fieldbackground=Color.CARD,
                    foreground=Color.TEXT, borderwidth=0)
    style.configure("Modern.Treeview.Heading", font=Font.SMALL,
                    background=Color.SIDEBAR, foreground=Color.TEXT_MUTED,
                    relief="flat", padding=(8, 8))
    style.map("Modern.Treeview.Heading", background=[("active", Color.SIDEBAR)])
    style.map("Modern.Treeview",
              background=[("selected", Color.PRIMARY_LIGHT)],
              foreground=[("selected", Color.TEXT)])

    container = tk.Frame(parent, bg=Color.CARD)
    container.pack(fill="both", expand=True, padx=2, pady=2)

    tree = ttk.Treeview(container, columns=cols, show="headings",
                        style="Modern.Treeview")
    for c, h, w in zip(cols, headings, widths):
        tree.heading(c, text=h, anchor="w")
        tree.column(c, width=w, anchor="w")

    for s in STATUS_COLORS:
        tree.tag_configure(s, foreground=STATUS_COLORS[s][0])

    vsb = ttk.Scrollbar(container, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=vsb.set)
    vsb.pack(side="right", fill="y")
    tree.pack(side="left", fill="both", expand=True)

    if not rows:
        tk.Label(container, text=empty_text, font=Font.BODY,
                 bg=Color.CARD, fg=Color.TEXT_MUTED).place(relx=0.5, rely=0.5,
                                                           anchor="center")
    for values, status in rows:
        tree.insert("", "end", values=values, tags=(status,))
    return tree


class AjukanDialog:
    """Dialog kecil untuk meminta keterangan izin/sakit."""

    def __init__(self, parent, status):
        self.result = None
        _, _, label = STATUS_COLORS[status]

        self.top = tk.Toplevel(parent)
        self.top.title(f"Pengajuan {label}")
        self.top.configure(bg=Color.CARD)
        self.top.resizable(False, False)
        self.top.transient(parent)
        self.top.grab_set()
        center_window(self.top, 380, 240)

        tk.Label(self.top, text=f"Pengajuan {label}", font=Font.H2,
                 bg=Color.CARD, fg=Color.TEXT).pack(anchor="w", padx=24, pady=(22, 2))
        tk.Label(self.top, text="Tuliskan keterangan / alasan:", font=Font.BODY,
                 bg=Color.CARD, fg=Color.TEXT_MUTED).pack(anchor="w", padx=24)

        self.txt = tk.Text(self.top, height=4, font=Font.BODY, relief="flat",
                           bg=Color.INPUT_BG, fg=Color.TEXT,
                           insertbackground=Color.TEXT, highlightthickness=1,
                           highlightbackground=Color.BORDER,
                           highlightcolor=Color.PRIMARY, wrap="word")
        self.txt.pack(fill="x", padx=24, pady=10)

        btns = tk.Frame(self.top, bg=Color.CARD)
        btns.pack(fill="x", padx=24, pady=(4, 18))
        ghost_button(btns, "Batal", self._cancel).pack(side="right", padx=(8, 0))
        primary_button(btns, "Kirim", self._ok).pack(side="right")

        self.txt.focus_set()
        parent.wait_window(self.top)

    def _ok(self):
        self.result = self.txt.get("1.0", "end").strip()
        self.top.destroy()

    def _cancel(self):
        self.result = None
        self.top.destroy()

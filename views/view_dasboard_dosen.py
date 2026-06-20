"""Dashboard Dosen — rekap kehadiran, laporan, dan ekspor."""

import tkinter as tk
from tkinter import messagebox, filedialog
from datetime import datetime

from controllers.controller_report import ReportController
from views.theme import (Color, Font, HoverButton, primary_button,
                         ghost_button, center_window, STATUS_COLORS)
from views.charts import donut_chart, legend, bar_chart
from views.view_dasboard_mahasiswa import build_table, tanggal_indo


class DosenDashboard:
    """Tampilan utama untuk dosen."""

    def __init__(self, root, user, on_logout):
        self.root = root
        self.user = user
        self.on_logout = on_logout

        self.root.title("SiAbsen — Dashboard Dosen")
        self.root.configure(bg=Color.BG)
        center_window(self.root, 1140, 700)

        self._build_layout()
        self.show_beranda()

    # ------------------------------------------------------------------ #
    def _build_layout(self):
        self.sidebar = tk.Frame(self.root, bg=Color.SIDEBAR, width=240)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)
        self._build_sidebar()

        self.content = tk.Frame(self.root, bg=Color.BG)
        self.content.pack(side="left", fill="both", expand=True)

    def _build_sidebar(self):
        brand = tk.Frame(self.sidebar, bg=Color.SIDEBAR)
        brand.pack(fill="x", pady=(26, 30), padx=22)
        tk.Label(brand, text="📋  SiAbsen", font=Font.H2,
                 bg=Color.SIDEBAR, fg="white").pack(anchor="w")
        tk.Label(brand, text="Portal Dosen", font=Font.SMALL,
                 bg=Color.SIDEBAR, fg="#94A3B8").pack(anchor="w", pady=(2, 0))

        self.nav_buttons = {}
        for key, label, icon in [("beranda", "Dashboard", "📊"),
                                  ("laporan", "Laporan Absensi", "📑")]:
            b = tk.Button(self.sidebar, text=f"   {icon}   {label}",
                          font=Font.BODY_BOLD, anchor="w", bd=0,
                          bg=Color.SIDEBAR, fg=Color.TEXT_ON_DARK,
                          activebackground=Color.SIDEBAR_HOVER,
                          activeforeground="white", cursor="hand2",
                          padx=20, pady=12,
                          command=lambda k=key: self._navigate(k))
            b.pack(fill="x", padx=12, pady=2)
            self.nav_buttons[key] = b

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
        tk.Label(info, text="Dosen", font=Font.SMALL,
                 bg=Color.SIDEBAR_HOVER, fg="#94A3B8").pack(anchor="w")

        HoverButton(bottom, Color.SIDEBAR_HOVER, Color.DANGER,
                    fg="white", text="⏏  Keluar",
                    command=self._logout).pack(fill="x")

    def _navigate(self, key):
        if key == "beranda":
            self.show_beranda()
        else:
            self.show_laporan()

    def _set_active(self, key):
        for k, b in self.nav_buttons.items():
            active = (k == key)
            b.config(bg=Color.PRIMARY if active else Color.SIDEBAR,
                     fg="white" if active else Color.TEXT_ON_DARK)

    def _clear_content(self):
        for w in self.content.winfo_children():
            w.destroy()

    # ------------------------------------------------------------------ #
    #  Page: Dashboard / Beranda
    # ------------------------------------------------------------------ #
    def show_beranda(self):
        self._clear_content()
        self._set_active("beranda")

        wrap = tk.Frame(self.content, bg=Color.BG)
        wrap.pack(fill="both", expand=True, padx=36, pady=28)

        tk.Label(wrap, text="Dashboard Kehadiran", font=Font.H1,
                 bg=Color.BG, fg=Color.TEXT).pack(anchor="w")
        tk.Label(wrap, text=tanggal_indo(datetime.now()),
                 font=Font.BODY, bg=Color.BG, fg=Color.TEXT_MUTED).pack(
            anchor="w", pady=(2, 22))

        stats = ReportController.today_stats()

        # stat cards row
        cards = tk.Frame(wrap, bg=Color.BG)
        cards.pack(fill="x")
        self._stat_card(cards, "Total Mahasiswa", stats["total_mahasiswa"],
                        Color.PRIMARY, "👥")
        self._stat_card(cards, "Hadir", stats["hadir"], Color.SUCCESS, "✓")
        self._stat_card(cards, "Izin / Sakit",
                        stats["izin"] + stats["sakit"], Color.WARNING, "📝")
        self._stat_card(cards, "Belum Absen", stats["belum_absen"],
                        Color.DANGER, "⏳")

        # charts row: distribusi hari ini + rekap keseluruhan
        self._build_charts(wrap, stats)

        # today's recap table
        tk.Label(wrap, text="Kehadiran Hari Ini", font=Font.H3,
                 bg=Color.BG, fg=Color.TEXT).pack(anchor="w", pady=(26, 10))

        card = tk.Frame(wrap, bg=Color.CARD, highlightbackground=Color.BORDER,
                        highlightthickness=1)
        card.pack(fill="both", expand=True)

        records = ReportController.by_date(ReportController.today_str())
        rows = [self._row_for(r) for r in records]
        build_table(card,
                    ("nama", "status", "masuk", "pulang", "ket"),
                    ("Nama Mahasiswa", "Status", "Jam Masuk", "Jam Pulang", "Keterangan"),
                    (220, 110, 110, 110, 240),
                    rows,
                    empty_text="Belum ada mahasiswa yang absen hari ini.")

    def _stat_card(self, parent, title, value, color, icon):
        card = tk.Frame(parent, bg=Color.CARD, highlightbackground=color,
                        highlightcolor=color, highlightthickness=1)
        card.pack(side="left", expand=True, fill="x", padx=6)

        # glowing accent strip on top
        tk.Frame(card, bg=color, height=3).pack(fill="x")

        inner = tk.Frame(card, bg=Color.CARD)
        inner.pack(fill="x", padx=18, pady=16)

        head = tk.Frame(inner, bg=Color.CARD)
        head.pack(fill="x")
        tk.Label(head, text=icon, font=(Font.H1[0], 16), bg=Color.CARD,
                 fg=color).pack(side="left")
        tk.Label(inner, text=str(value), font=Font.DISPLAY, bg=Color.CARD,
                 fg=color).pack(anchor="w", pady=(6, 0))
        tk.Label(inner, text=title, font=Font.SMALL, bg=Color.CARD,
                 fg=Color.TEXT_MUTED).pack(anchor="w")

    def _build_charts(self, parent, stats):
        """Dua diagram: distribusi status hari ini + rekap keseluruhan."""
        row = tk.Frame(parent, bg=Color.BG)
        row.pack(fill="x", pady=(24, 0))

        # --- Donut: distribusi status hari ini ---
        donut_card = tk.Frame(row, bg=Color.CARD,
                              highlightbackground=Color.BORDER,
                              highlightthickness=1)
        donut_card.pack(side="left", fill="both", expand=True, padx=(0, 9))

        tk.Label(donut_card, text="Distribusi Status Hari Ini", font=Font.H3,
                 bg=Color.CARD, fg=Color.TEXT).pack(anchor="w", padx=18,
                                                    pady=(16, 4))

        today_seg = [
            ("Hadir", stats["hadir"], Color.SUCCESS),
            ("Izin", stats["izin"], Color.WARNING),
            ("Sakit", stats["sakit"], Color.INFO),
            ("Belum Absen", stats["belum_absen"], Color.TEXT_MUTED),
        ]
        body = tk.Frame(donut_card, bg=Color.CARD)
        body.pack(fill="both", expand=True, padx=18, pady=(0, 16))
        donut_chart(body, today_seg, size=180,
                    center_value=stats["total_mahasiswa"],
                    center_label="Mahasiswa").pack(side="left")
        legend(body, today_seg).pack(side="left", fill="x", expand=True,
                                     padx=(18, 0))

        # --- Bar: rekap keseluruhan (semua tanggal) ---
        bar_card = tk.Frame(row, bg=Color.CARD,
                            highlightbackground=Color.BORDER,
                            highlightthickness=1)
        bar_card.pack(side="left", fill="both", expand=True, padx=(9, 0))

        tk.Label(bar_card, text="Rekap Keseluruhan", font=Font.H3,
                 bg=Color.CARD, fg=Color.TEXT).pack(anchor="w", padx=18,
                                                    pady=(16, 4))

        overall = ReportController.overall_summary()
        overall_seg = [
            ("Hadir", overall["hadir"], Color.SUCCESS),
            ("Izin", overall["izin"], Color.WARNING),
            ("Sakit", overall["sakit"], Color.INFO),
            ("Alpha", overall["alpha"], Color.DANGER),
        ]
        bb = tk.Frame(bar_card, bg=Color.CARD)
        bb.pack(fill="both", expand=True, padx=18, pady=(0, 16))
        bar_chart(bb, overall_seg, width=380, height=180).pack(fill="x")

    # ------------------------------------------------------------------ #
    #  Page: Laporan
    # ------------------------------------------------------------------ #
    def show_laporan(self):
        self._clear_content()
        self._set_active("laporan")

        wrap = tk.Frame(self.content, bg=Color.BG)
        wrap.pack(fill="both", expand=True, padx=36, pady=28)

        header = tk.Frame(wrap, bg=Color.BG)
        header.pack(fill="x")
        left = tk.Frame(header, bg=Color.BG)
        left.pack(side="left")
        tk.Label(left, text="Laporan Absensi", font=Font.H1,
                 bg=Color.BG, fg=Color.TEXT).pack(anchor="w")
        tk.Label(left, text="Filter berdasarkan tanggal lalu ekspor ke CSV",
                 font=Font.BODY, bg=Color.BG, fg=Color.TEXT_MUTED).pack(anchor="w")

        # filter bar
        filterbar = tk.Frame(wrap, bg=Color.BG)
        filterbar.pack(fill="x", pady=(18, 14))

        tk.Label(filterbar, text="Tanggal (YYYY-MM-DD):", font=Font.BODY,
                 bg=Color.BG, fg=Color.TEXT).pack(side="left")
        self.date_entry = tk.Entry(filterbar, font=Font.BODY, relief="flat",
                                   bg=Color.INPUT_BG, fg=Color.TEXT,
                                   insertbackground=Color.TEXT,
                                   highlightthickness=1,
                                   highlightbackground=Color.BORDER,
                                   highlightcolor=Color.PRIMARY, width=16)
        self.date_entry.insert(0, ReportController.today_str())
        self.date_entry.pack(side="left", padx=10, ipady=6)

        primary_button(filterbar, "🔍  Tampilkan",
                       self._apply_filter).pack(side="left", padx=(0, 8))
        ghost_button(filterbar, "Semua Data",
                     self._show_all).pack(side="left", padx=(0, 8))
        HoverButton(filterbar, Color.SUCCESS, "#059669", fg="white",
                    text="⬇  Ekspor CSV",
                    command=self._export).pack(side="right")

        self.table_card = tk.Frame(wrap, bg=Color.CARD,
                                    highlightbackground=Color.BORDER,
                                    highlightthickness=1)
        self.table_card.pack(fill="both", expand=True)

        self._current_records = []
        self._apply_filter()

    def _render_report(self, records):
        self._current_records = records
        for w in self.table_card.winfo_children():
            w.destroy()
        rows = [self._row_for(r, with_date=True) for r in records]
        build_table(self.table_card,
                    ("tanggal", "nama", "status", "masuk", "pulang", "ket"),
                    ("Tanggal", "Nama", "Status", "Masuk", "Pulang", "Keterangan"),
                    (120, 190, 100, 90, 90, 200),
                    rows,
                    empty_text="Tidak ada data untuk filter ini.")

    def _apply_filter(self):
        tgl = self.date_entry.get().strip()
        try:
            datetime.strptime(tgl, "%Y-%m-%d")
        except ValueError:
            messagebox.showwarning("Format salah",
                                   "Gunakan format tanggal YYYY-MM-DD.")
            return
        self._render_report(ReportController.by_date(tgl))

    def _show_all(self):
        self._render_report(ReportController.all_records())

    def _export(self):
        if not self._current_records:
            messagebox.showinfo("Ekspor", "Tidak ada data untuk diekspor.")
            return
        path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV file", "*.csv")],
            initialfile=f"laporan_absensi_{ReportController.today_str()}.csv")
        if not path:
            return
        _, msg = ReportController.export_csv(path, self._current_records)
        messagebox.showinfo("Ekspor", msg)

    # ------------------------------------------------------------------ #
    def _row_for(self, r, with_date=False):
        _, _, label = STATUS_COLORS.get(r["status"], (None, None, r["status"]))
        masuk = (r["jam_masuk"] or "-")[:5] if r["jam_masuk"] else "-"
        pulang = (r["jam_pulang"] or "-")[:5] if r["jam_pulang"] else "-"
        ket = r["keterangan"] or "-"
        if with_date:
            return (r["tanggal"], r["nama"], label, masuk, pulang, ket), r["status"]
        return (r["nama"], label, masuk, pulang, ket), r["status"]

    def _logout(self):
        if messagebox.askyesno("Keluar", "Yakin ingin keluar dari aplikasi?"):
            self.on_logout()

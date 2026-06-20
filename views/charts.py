"""
Komponen diagram sederhana berbasis tkinter Canvas.

Dipakai di dashboard dosen & mahasiswa untuk memvisualkan distribusi
status kehadiran (Hadir / Izin / Sakit / Alpha / dll) tanpa dependensi
eksternal seperti matplotlib.
"""

import tkinter as tk

from views.theme import Color, Font


def donut_chart(parent, segments, size=190, hole=0.58,
                center_value=None, center_label="Total", bg=Color.CARD):
    """Gambar donut chart.

    `segments` : list of (label, value, color).
    Mengembalikan widget Canvas yang sudah berisi gambar.
    """
    canvas = tk.Canvas(parent, width=size, height=size, bg=bg,
                       highlightthickness=0, bd=0)

    pad = 12
    x0, y0, x1, y1 = pad, pad, size - pad, size - pad
    cx, cy = size / 2, size / 2

    nonzero = [(l, v, c) for (l, v, c) in segments if v > 0]
    total = sum(v for _, v, _ in nonzero)

    if total <= 0:
        canvas.create_oval(x0, y0, x1, y1, outline=Color.BORDER, width=10)
        canvas.create_text(cx, cy, text="Belum ada\ndata", justify="center",
                           font=Font.SMALL, fill=Color.TEXT_MUTED)
        return canvas

    if len(nonzero) == 1:
        # Tk tidak menggambar arc 360°, jadi pakai oval penuh.
        _, _, color = nonzero[0]
        canvas.create_oval(x0, y0, x1, y1, fill=color, outline=bg, width=2)
    else:
        start = 90.0
        for _, value, color in nonzero:
            extent = -360.0 * value / total
            canvas.create_arc(x0, y0, x1, y1, start=start, extent=extent,
                              fill=color, outline=bg, width=2, style=tk.PIESLICE)
            start += extent

    # lubang tengah -> efek donut
    r = (size - 2 * pad) / 2 * hole
    canvas.create_oval(cx - r, cy - r, cx + r, cy + r, fill=bg, outline=bg)

    value_text = str(center_value if center_value is not None else total)
    canvas.create_text(cx, cy - 9, text=value_text, font=Font.H1, fill=Color.TEXT)
    canvas.create_text(cx, cy + 15, text=center_label, font=Font.SMALL,
                       fill=Color.TEXT_MUTED)
    return canvas


def legend(parent, segments, bg=Color.CARD, show_pct=True):
    """Daftar legenda untuk donut/bar chart.

    `segments` : list of (label, value, color).
    """
    frame = tk.Frame(parent, bg=bg)
    total = sum(v for _, v, _ in segments) or 1
    for label, value, color in segments:
        row = tk.Frame(frame, bg=bg)
        row.pack(fill="x", pady=3)
        # kotak warna
        tk.Frame(row, bg=color, width=12, height=12).pack(side="left", pady=2)
        tk.Label(row, text=f"  {label}", font=Font.BODY, bg=bg,
                 fg=Color.TEXT).pack(side="left")
        pct = f"  ({value * 100 // total}%)" if show_pct else ""
        tk.Label(row, text=f"{value}{pct}", font=Font.BODY_BOLD, bg=bg,
                 fg=color).pack(side="right")
    return frame


def bar_chart(parent, segments, width=420, height=200, bg=Color.CARD):
    """Bar chart vertikal sederhana.

    `segments` : list of (label, value, color).
    """
    canvas = tk.Canvas(parent, width=width, height=height, bg=bg,
                       highlightthickness=0, bd=0)

    pad_left, pad_right = 16, 16
    pad_top, pad_bottom = 16, 34
    plot_w = width - pad_left - pad_right
    plot_h = height - pad_top - pad_bottom
    base_y = height - pad_bottom

    max_val = max((v for _, v, _ in segments), default=0)
    # garis dasar
    canvas.create_line(pad_left, base_y, width - pad_right, base_y,
                       fill=Color.BORDER)

    if max_val <= 0:
        canvas.create_text(width / 2, height / 2, text="Belum ada data",
                           font=Font.SMALL, fill=Color.TEXT_MUTED)
        return canvas

    n = len(segments)
    slot = plot_w / n
    bar_w = min(slot * 0.55, 70)

    for i, (label, value, color) in enumerate(segments):
        cx = pad_left + slot * (i + 0.5)
        bar_h = plot_h * value / max_val if max_val else 0
        top = base_y - bar_h
        canvas.create_rectangle(cx - bar_w / 2, top, cx + bar_w / 2, base_y,
                                fill=color, outline=bg)
        if value > 0:
            canvas.create_text(cx, top - 10, text=str(value),
                               font=Font.BODY_BOLD, fill=Color.TEXT)
        canvas.create_text(cx, base_y + 16, text=label, font=Font.SMALL,
                           fill=Color.TEXT_MUTED)
    return canvas

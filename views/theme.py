"""
Theme & reusable UI helpers for the Absensi app.

Centralises the colour palette, fonts and a few small styled-widget
factories so every view shares one consistent, modern look.
"""

import tkinter as tk
from tkinter import font as tkfont


# --------------------------------------------------------------------------- #
#  Colour palette
# --------------------------------------------------------------------------- #
class Color:
    """Dark-mode palette — navy/slate surfaces with neon indigo accent."""

    # Brand / accent
    PRIMARY = "#6366F1"        # indigo-500 (neon)
    PRIMARY_DARK = "#4F46E5"   # indigo-600 (hover)
    PRIMARY_LIGHT = "#1E1B4B"  # indigo-950 (dark tint surface)
    GLOW = "#818CF8"           # indigo-400 (accent / glow lines)

    # Surfaces (darkest -> lightest)
    BG = "#0B1120"             # app background (near-black navy)
    SIDEBAR = "#0F172A"        # slate-900 sidebar
    CARD = "#1E293B"           # slate-800 cards / panels
    SIDEBAR_HOVER = "#1E293B"  # slate-800
    INPUT_BG = "#0F172A"       # input field background

    # Text
    TEXT = "#E2E8F0"           # slate-200 (primary text on dark)
    TEXT_MUTED = "#94A3B8"     # slate-400
    TEXT_ON_DARK = "#E2E8F0"   # slate-200
    TEXT_ON_PRIMARY = "#FFFFFF"

    # Status (brighter tones for dark bg + dark tinted pills)
    SUCCESS = "#34D399"        # emerald-400 (hadir)
    SUCCESS_BG = "#0D3D2E"
    WARNING = "#FBBF24"        # amber-400   (izin)
    WARNING_BG = "#3D2E0A"
    INFO = "#60A5FA"           # blue-400    (sakit)
    INFO_BG = "#0E2A4D"
    DANGER = "#F87171"         # red-400     (alpha)
    DANGER_BG = "#3D1515"

    BORDER = "#334155"         # slate-700 (subtle)


STATUS_COLORS = {
    "hadir":  (Color.SUCCESS, Color.SUCCESS_BG, "Hadir"),
    "izin":   (Color.WARNING, Color.WARNING_BG, "Izin"),
    "sakit":  (Color.INFO,    Color.INFO_BG,    "Sakit"),
    "alpha":  (Color.DANGER,  Color.DANGER_BG,  "Alpha"),
}


# --------------------------------------------------------------------------- #
#  Fonts
# --------------------------------------------------------------------------- #
FONT_FAMILY = "Segoe UI"


def f(size, weight="normal"):
    """Shorthand font tuple."""
    return (FONT_FAMILY, size, weight)


class Font:
    DISPLAY = (FONT_FAMILY, 28, "bold")
    H1 = (FONT_FAMILY, 22, "bold")
    H2 = (FONT_FAMILY, 16, "bold")
    H3 = (FONT_FAMILY, 13, "bold")
    BODY = (FONT_FAMILY, 11)
    BODY_BOLD = (FONT_FAMILY, 11, "bold")
    SMALL = (FONT_FAMILY, 9)
    BUTTON = (FONT_FAMILY, 11, "bold")


# --------------------------------------------------------------------------- #
#  Widget factories
# --------------------------------------------------------------------------- #
class HoverButton(tk.Button):
    """A flat tk.Button that changes colour on hover."""

    def __init__(self, master, bg, hover_bg, fg="#FFFFFF", **kw):
        kw.setdefault("font", Font.BUTTON)
        kw.setdefault("relief", "flat")
        kw.setdefault("bd", 0)
        kw.setdefault("cursor", "hand2")
        kw.setdefault("activebackground", hover_bg)
        kw.setdefault("activeforeground", fg)
        kw.setdefault("padx", 16)
        kw.setdefault("pady", 10)
        super().__init__(master, bg=bg, fg=fg, **kw)
        self._bg = bg
        self._hover_bg = hover_bg
        self.bind("<Enter>", lambda e: self.config(bg=self._hover_bg))
        self.bind("<Leave>", lambda e: self.config(bg=self._bg))

    def set_colors(self, bg, hover_bg):
        self._bg, self._hover_bg = bg, hover_bg
        self.config(bg=bg)


def primary_button(master, text, command, **kw):
    return HoverButton(master, Color.PRIMARY, Color.PRIMARY_DARK,
                       text=text, command=command, **kw)


def ghost_button(master, text, command, **kw):
    """Subtle button on light backgrounds."""
    btn = HoverButton(master, Color.BG, Color.BORDER, fg=Color.TEXT,
                      text=text, command=command, **kw)
    btn.config(activeforeground=Color.TEXT)
    return btn


def card(master, **kw):
    """A white rounded-ish panel (flat with subtle border)."""
    kw.setdefault("bg", Color.CARD)
    kw.setdefault("highlightbackground", Color.BORDER)
    kw.setdefault("highlightthickness", 1)
    kw.setdefault("bd", 0)
    return tk.Frame(master, **kw)


def status_badge(master, status):
    """A small coloured pill describing an attendance status."""
    fg, bg, label = STATUS_COLORS.get(status, (Color.TEXT_MUTED, Color.BG, status))
    lbl = tk.Label(master, text=f"  {label}  ", bg=bg, fg=fg,
                   font=Font.SMALL, pady=3)
    return lbl


def center_window(win, width, height):
    """Center a Toplevel/Tk window on screen."""
    win.update_idletasks()
    sw = win.winfo_screenwidth()
    sh = win.winfo_screenheight()
    x = (sw - width) // 2
    y = (sh - height) // 2 - 20
    win.geometry(f"{width}x{height}+{x}+{y}")


def glow_card(master, accent=Color.PRIMARY, **kw):
    """A card whose border uses an accent colour to fake a soft glow."""
    kw.setdefault("bg", Color.CARD)
    kw.setdefault("highlightbackground", accent)
    kw.setdefault("highlightcolor", accent)
    kw.setdefault("highlightthickness", 1)
    kw.setdefault("bd", 0)
    return tk.Frame(master, **kw)


def style_entry(entry, placeholder=None):
    """Apply consistent styling to a tk.Entry (with optional placeholder)."""
    entry.config(font=Font.BODY, relief="flat", bg=Color.INPUT_BG,
                 highlightthickness=1, highlightbackground=Color.BORDER,
                 highlightcolor=Color.PRIMARY, fg=Color.TEXT,
                 insertbackground=Color.TEXT)
    if placeholder:
        attach_placeholder(entry, placeholder)
    return entry


def attach_placeholder(entry, text, color=Color.TEXT_MUTED, normal=Color.TEXT):
    """Add placeholder behaviour to an Entry."""
    state = {"placeholder": True}

    def show():
        entry.delete(0, "end")
        entry.insert(0, text)
        entry.config(fg=color)
        state["placeholder"] = True

    def on_focus_in(_):
        if state["placeholder"]:
            entry.delete(0, "end")
            entry.config(fg=normal)
            state["placeholder"] = False

    def on_focus_out(_):
        if not entry.get():
            show()

    entry.bind("<FocusIn>", on_focus_in)
    entry.bind("<FocusOut>", on_focus_out)
    show()
    entry._is_placeholder = lambda: state["placeholder"]
    return entry

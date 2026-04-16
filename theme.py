"""
Fresh market · light organic design system for Real Mart (tkinter).

Palette: forest greens, warm wood accents, soft citrus highlights — premium grocery UI.
Legacy names ORANGE / ORANGE_* map to primary greens so existing screens keep working.
"""
import sys
import os
import tkinter as tk
from tkinter import ttk
try:
    from PIL import Image, ImageTk
except ImportError:
    Image = ImageTk = None


def check_tkinter_or_exit():
    """
    Fail fast with a clear message if Tcl/Tk is missing (common with broken
    or partial Python installs, e.g. wrong PATH to python.exe).
    """
    try:
        import ctypes
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        try:
            import ctypes
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass

    try:
        r = tk.Tk()
        r.withdraw()
        r.update_idletasks()
        r.destroy()
    except tk.TclError as e:
        msg = (
            "Real Mart could not start the windowing system (Tkinter/Tcl).\n\n"
            f"Technical detail: {e}\n\n"
            "What to do:\n"
            "1. Install or repair Python from https://www.python.org/downloads/\n"
            '   Enable "tcl/tk and IDLE" in the installer.\n'
            "2. Or run with another version:  py -3.12 main.py\n"
            "3. Avoid embedded/incomplete Python builds that omit Tcl."
        )
        print(msg, file=sys.stderr)
        try:
            import ctypes

            ctypes.windll.user32.MessageBoxW(0, msg, "Real Mart — Tkinter error", 0x10)
        except Exception:
            pass
        raise SystemExit(1) from e


# —— Palette (fresh retail / wood / off-white) ——
BG_ROOT = "#F3F6F2"
BG_ELEVATED = "#FFFFFF"
BG_PANEL = "#EDE8E0"
CARD = "#FFFFFF"
CARD_SOFT = "#EEF2EC"

# Primary = deep forest green (kept as ORANGE* for backward compatibility)
PRIMARY = "#1B4332"
PRIMARY_LIGHT = "#2D6A4F"
PRIMARY_DIM = "#081C15"
ACCENT_BOTANICAL = "#95D5B2"
ACCENT_SAGE = "#D8F3DC"
ACCENT_SUN = ACCENT_BOTANICAL
ACCENT_SUN_SOFT = ACCENT_SAGE
WOOD_BORDER = "#B7A99A"
WOOD_MUTED = "#8E7D6A"

ORANGE = PRIMARY
ORANGE_HOVER = PRIMARY_LIGHT
ORANGE_DIM = PRIMARY_DIM
ORANGE_GLOW = PRIMARY_LIGHT

WHITE = "#FFFFFF"
TEXT_ON_DARK = "#FFFFFF"
TEXT_MUTED = "#6B7B6B"
TEXT_ON_LIGHT = "#1A231A"
TEXT_SUB = "#4A5D4A"

BORDER_SUBTLE = "#D5DDD4"
SHADOW = "#C8D2C4"

# Prefer Inter / Poppins if the OS lists them; otherwise Segoe UI.
def _pick_ui_family():
    import tkinter.font as tkfont

    r = tk.Tk()
    r.withdraw()
    try:
        fams = set(tkfont.families())
        for name in ("Inter", "Inter Medium", "Poppins Medium", "Poppins", "Segoe UI Variable Display", "Segoe UI"):
            if name in fams:
                return name
    except Exception:
        pass
    finally:
        r.destroy()
    return "Segoe UI"


FONT_FAMILY = _pick_ui_family()

ZOOM_FACTOR = 0

def update_zoom(amount):
    global ZOOM_FACTOR
    ZOOM_FACTOR += amount
    _refresh_fonts()

def _refresh_fonts():
    global FONT_UI, FONT_UI_SM, FONT_BTN, FONT_SECTION, FONT_TITLE, FONT_HERO, FONT_SMALL, FONT_MONO
    FONT_UI = (FONT_FAMILY, 12 + ZOOM_FACTOR)
    FONT_UI_SM = (FONT_FAMILY, 10 + ZOOM_FACTOR)
    FONT_BTN = (FONT_FAMILY, 11 + ZOOM_FACTOR, "bold")
    FONT_SECTION = (FONT_FAMILY, 14 + ZOOM_FACTOR, "bold")
    FONT_TITLE = (FONT_FAMILY, 28 + ZOOM_FACTOR, "bold")
    FONT_HERO = (FONT_FAMILY, 44 + ZOOM_FACTOR, "bold")
    FONT_SMALL = (FONT_FAMILY, 9 + ZOOM_FACTOR)
    FONT_MONO = ("Consolas", 11 + ZOOM_FACTOR)

_refresh_fonts()


def setup_ttk(master):
    s = ttk.Style(master)
    try:
        s.theme_use("clam")
    except tk.TclError:
        pass  # pragma: no cover

    s.configure("RM.TFrame", background=BG_ROOT)
    s.configure("RM.Card.TFrame", background=CARD)

    s.configure(
        "RM.Treeview",
        background=CARD,
        fieldbackground=CARD,
        foreground=TEXT_ON_LIGHT,
        rowheight=40,
        font=FONT_UI,
    )
    s.configure(
        "RM.Treeview.Heading",
        background=PRIMARY_DIM,
        foreground=WHITE,
        font=(FONT_FAMILY, 9, "bold"),
        relief="flat",
    )
    s.map(
        "RM.Treeview",
        background=[("selected", PRIMARY_LIGHT)],
        foreground=[("selected", WHITE)],
    )

    s.configure(
        "RM.TCombobox",
        fieldbackground=CARD,
        background=CARD_SOFT,
        foreground=TEXT_ON_LIGHT,
        arrowcolor=PRIMARY_DIM,
        padding=14,
    )
    s.map("RM.TCombobox", fieldbackground=[("readonly", CARD)])

    s.configure(
        "RM.TEntry",
        fieldbackground=CARD,
        foreground=TEXT_ON_LIGHT,
        padding=14,
    )


def style_root(window, bg=BG_ROOT):
    window.configure(bg=bg)


def btn_primary(widget):
    widget.configure(
        bg=PRIMARY,
        fg=WHITE,
        activebackground=PRIMARY_LIGHT,
        activeforeground=WHITE,
        relief="flat",
        borderwidth=0,
        cursor="hand2",
        font=FONT_BTN,
        padx=18,
        pady=9,
        highlightthickness=0,
    )


def btn_secondary(widget):
    widget.configure(
        bg=CARD,
        fg=PRIMARY_DIM,
        activebackground=CARD_SOFT,
        activeforeground=PRIMARY,
        relief="flat",
        borderwidth=1,
        highlightbackground=WOOD_BORDER,
        highlightcolor=PRIMARY,
        highlightthickness=1,
        cursor="hand2",
        font=FONT_BTN,
        padx=14,
        pady=8,
    )


def btn_ghost(widget):
    widget.configure(
        bg=BG_ROOT,
        fg=TEXT_SUB,
        activebackground=CARD_SOFT,
        activeforeground=PRIMARY,
        relief="flat",
        borderwidth=0,
        cursor="hand2",
        font=FONT_UI,
    )


def entry_light(widget):
    widget.configure(
        relief="flat",
        highlightthickness=1,
        highlightbackground=BORDER_SUBTLE,
        highlightcolor=PRIMARY,
        bg=CARD,
        fg=TEXT_ON_LIGHT,
        insertbackground=TEXT_ON_LIGHT,
        font=FONT_UI,
    )


def label_dark(widget):
    widget.configure(bg=BG_ROOT, fg=TEXT_ON_LIGHT, font=FONT_UI)


def label_muted(widget):
    widget.configure(bg=BG_ROOT, fg=TEXT_MUTED, font=FONT_UI_SM)


def label_on_card(widget):
    widget.configure(bg=CARD, fg=TEXT_ON_LIGHT, font=FONT_UI)


def header_bar(parent, title, right_widget=None):
    """Primary green top bar; returns inner frame for optional extra widgets."""
    bar = tk.Frame(parent, bg=PRIMARY, height=64)
    bar.pack(fill=tk.X)
    bar.pack_propagate(False)
    inner = tk.Frame(bar, bg=PRIMARY)
    inner.pack(fill=tk.BOTH, expand=True, padx=24, pady=12)
    tk.Label(
        inner,
        text=title,
        font=FONT_SECTION,
        bg=PRIMARY,
        fg=WHITE,
    ).pack(side=tk.LEFT)
    if right_widget is not None:
        right_widget.pack(side=tk.RIGHT, padx=(16, 0))
    return bar


def accent_strip(parent):
    """Thin botanical accent under headers."""
    f = tk.Frame(parent, bg=PRIMARY_LIGHT, height=3)
    f.pack(fill=tk.X)
    return f


def load_image(filename, size=None):
    """Safe image loader with optional resizing (requires PIL)."""
    path = os.path.join("images", filename)
    if not os.path.exists(path):
        return None
    try:
        if Image and ImageTk:
            img = Image.open(path)
            if size:
                img = img.resize(size, Image.Resampling.LANCZOS)
            return ImageTk.PhotoImage(img)
        else:
            # Fallback to native Tkinter PhotoImage (no resizing, only PNG/GIF)
            return tk.PhotoImage(file=path)
    except Exception as e:
        print(f"Error loading {filename}: {e}")
        return None


def apply_background(widget, image_name, opacity=0.1):
    """Applies an image as a background to a label or canvas (simulated)."""
    # Note: True transparency is difficult in Tkinter; usually we use a flat color
    # or a dedicated label placed behind everything.
    pass


def bind_hover(widget, enter_bg, leave_bg, enter_fg=None, leave_fg=None):
    """Subtle hover feedback."""
    def on_enter(_):
        widget.configure(bg=enter_bg)
        if enter_fg is not None:
            widget.configure(fg=enter_fg)

    def on_leave(_):
        widget.configure(bg=leave_bg)
        if leave_fg is not None:
            widget.configure(fg=leave_fg)

    widget.bind("<Enter>", on_enter)
    widget.bind("<Leave>", on_leave)

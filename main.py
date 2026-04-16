__author__ = "macaw"
import os
import shutil
import subprocess
import sys

# --- Relaunch Repair Logic (Ensures app starts if current Python is broken) ---
def maybe_relaunch_this_script():
    # Avoid infinite loops when relaunched
    if os.environ.get("REAL_MART_CHILD") == "1":
        return
    if sys.platform != "win32":
        return
    
    # Check if current environment can load Tkinter (Broken in some Python 3.14 installs)
    broken = False
    try:
        import tkinter as tk
        w = tk.Tk()
        w.withdraw()
        w.destroy()
    except Exception:
        broken = True
    
    if not broken:
        return

    # If broken, find a working Python (like 3.12) silently
    py_exec = shutil.which("python")
    py_launcher = shutil.which("py")
    script = os.path.abspath(sys.argv[0])
    root = os.path.dirname(script)
    
    candidates = []
    if py_launcher:
        candidates.append([py_launcher, "-3.12"])
    if py_exec and "Python314" not in py_exec:
        candidates.append([py_exec])
        
    for cmd in candidates:
        try:
            test_cmd = cmd + ["-c", "import tkinter as tk; w=tk.Tk(); w.withdraw(); w.destroy()"]
            with open(os.devnull, 'w') as null:
                r = subprocess.run(test_cmd, stderr=null, stdout=null, timeout=4)
                if r.returncode == 0:
                    env = os.environ.copy()
                    env["REAL_MART_CHILD"] = "1"
                    subprocess.Popen(cmd + [script] + sys.argv[1:], cwd=root, env=env)
                    sys.exit(0)
        except Exception:
            continue

maybe_relaunch_this_script()

print("Real Mart - Launching POS...")

import tkinter as tk
from tkinter import messagebox
import theme as T

_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
os.chdir(_SCRIPT_DIR)
T.check_tkinter_or_exit()


main = tk.Tk()
main.geometry("1920x1080")
main.state('zoomed')
main.title("Real Mart")
main.resizable(True, True)
T.style_root(main)
T.setup_ttk(main)


def Exit():
    sure = messagebox.askyesno("Exit", "Are you sure you want to exit?", parent=main)
    if sure:
        main.destroy()


main.protocol("WM_DELETE_WINDOW", Exit)


import employee
import admin

def render_main_menu():
    for widget in main.winfo_children():
        widget.destroy()
    build_main_menu(main)

def emp():
    employee.start_staff_pos(main, render_main_menu)

def adm():
    admin.start_admin_hub(main, render_main_menu)



# —— Layout Elements ——
img_refs = {}

def build_main_menu(main):
    # —— Layout ——
    outer = tk.Frame(main, bg=T.BG_ROOT)
    outer.pack(fill=tk.BOTH, expand=True)

    # Asset loading
    hero_img = T.load_image("hero_green.png", size=(580, 700))
    leaf_ico = T.load_image("leaf_icon.png", size=(64, 64))
    img_refs['hero'] = hero_img
    img_refs['leaf'] = leaf_ico

    # Left Branding / Splash
    side_frame = tk.Frame(outer, bg=T.PRIMARY_DIM, width=480)
    side_frame.pack(side=tk.LEFT, fill=tk.Y)
    side_frame.pack_propagate(False)

    if hero_img:
        lbl_hero = tk.Label(side_frame, image=hero_img, bg=T.PRIMARY_DIM)
        lbl_hero.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
    
    # Overlay on side_frame
    overlay = tk.Frame(side_frame, bg="#000000") # Tiny shadow-ish thing
    # Real Mart Text on side
    tk.Label(
        side_frame,
        text="REAL\nMART",
        font=(T.FONT_FAMILY, 48, "bold"),
        bg=T.PRIMARY_DIM,
        fg=T.WHITE,
        justify=tk.LEFT
    ).place(x=40, y=60)
    
    tk.Label(
        side_frame,
        text="Premium Retail Management",
        font=T.FONT_UI,
        bg=T.PRIMARY_DIM,
        fg=T.ACCENT_BOTANICAL
    ).place(x=40, y=190)

    # Right Content Area
    content = tk.Frame(outer, bg=T.BG_ROOT)
    content.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=60, pady=40)
    
    # Header in content
    tk.Label(
        content,
        text="Welcome back,",
        font=T.FONT_SECTION,
        bg=T.BG_ROOT,
        fg=T.TEXT_MUTED,
    ).pack(anchor=tk.W)
    
    tk.Label(
        content,
        text="Choose Workspace",
        font=T.FONT_HERO,
        bg=T.BG_ROOT,
        fg=T.PRIMARY_DIM,
    ).pack(anchor=tk.W, pady=(4, 40))
    
    card = tk.Frame(
        content,
        bg=T.CARD,
        highlightthickness=1,
        highlightbackground=T.WOOD_BORDER,
        padx=40,
        pady=36,
    )
    card.pack(fill=tk.X, pady=(0, 24))
    
    inner = tk.Frame(card, bg=T.CARD)
    inner.pack(fill=tk.X)
    
    left_col = tk.Frame(inner, bg=T.CARD)
    left_col.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 24))
    
    tk.Label(
        left_col,
        text="Staff POS",
        font=T.FONT_TITLE,
        bg=T.CARD,
        fg=T.TEXT_ON_LIGHT,
    ).pack(anchor=tk.W)
    tk.Label(
        left_col,
        text="Billing, cart, and customer checkout.",
        font=T.FONT_UI_SM,
        bg=T.CARD,
        fg=T.TEXT_SUB,
    ).pack(anchor=tk.W, pady=(6, 16))
    
    b_staff = tk.Button(
        left_col,
        text="  Open billing  →",
        command=emp,
        bg=T.PRIMARY,
        fg=T.WHITE,
        activebackground=T.PRIMARY_LIGHT,
        activeforeground=T.WHITE,
        relief="flat",
        cursor="hand2",
        font=T.FONT_BTN,
        padx=24,
        pady=14,
    )
    b_staff.pack(anchor=tk.W)
    T.bind_hover(b_staff, T.PRIMARY_LIGHT, T.PRIMARY)
    
    tk.Frame(inner, bg=T.WOOD_BORDER, width=1).pack(side=tk.LEFT, fill=tk.Y, padx=8)
    
    right_col = tk.Frame(inner, bg=T.CARD)
    right_col.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(24, 0))
    
    tk.Label(
        right_col,
        text="Admin hub",
        font=T.FONT_TITLE,
        bg=T.CARD,
        fg=T.TEXT_ON_LIGHT,
    ).pack(anchor=tk.W)
    tk.Label(
        right_col,
        text="Inventory, team, invoices, and reports.",
        font=T.FONT_UI_SM,
        bg=T.CARD,
        fg=T.TEXT_SUB,
    ).pack(anchor=tk.W, pady=(6, 16))
    
    b_admin = tk.Button(
        right_col,
        text="  Open admin  →",
        command=adm,
        bg=T.PRIMARY,
        fg=T.WHITE,
        activebackground=T.PRIMARY_LIGHT,
        activeforeground=T.WHITE,
        relief="flat",
        cursor="hand2",
        font=T.FONT_BTN,
        padx=24,
        pady=14,
    )
    b_admin.pack(anchor=tk.W)
    T.bind_hover(b_admin, T.PRIMARY_LIGHT, T.PRIMARY)
    
    # Bottom Decoration
    if leaf_ico:
        l_icon = tk.Label(content, image=leaf_ico, bg=T.BG_ROOT)
        l_icon.place(relx=1.0, rely=1.0, x=-20, y=-60, anchor=tk.SE)

    footer = tk.Frame(content, bg=T.BG_ROOT)
    footer.pack(fill=tk.X, side=tk.BOTTOM, pady=(16, 0))
    tk.Label(
        footer,
        text="Fresh · Organized · Premium grocery",
        font=T.FONT_SMALL,
        bg=T.BG_ROOT,
        fg=T.TEXT_MUTED,
    ).pack(side=tk.LEFT)
    
    exit_btn = tk.Button(
        footer,
        text="Exit",
        command=Exit,
        bg=T.CARD,
        fg=T.TEXT_SUB,
        activebackground=T.CARD_SOFT,
        activeforeground=T.PRIMARY_DIM,
        relief="flat",
        cursor="hand2",
        font=T.FONT_UI_SM,
        padx=10,
        pady=4,
        highlightthickness=1,
        highlightbackground=T.BORDER_SUBTLE,
    )
    exit_btn.pack(side=tk.RIGHT)
    zoom_f = tk.Frame(footer, bg=T.BG_ROOT)
    zoom_f.pack(side=tk.RIGHT, padx=(0, 12))
    
    def do_zoom_out():
        T.update_zoom(-1)
        T.setup_ttk(main)
        render_main_menu()
    def do_zoom_in():
        T.update_zoom(1)
        T.setup_ttk(main)
        render_main_menu()
        
    zb1 = tk.Button(zoom_f, text="-", command=do_zoom_out, font=T.FONT_BTN, bg=T.CARD, fg=T.TEXT_SUB, width=2)
    zb1.pack(side=tk.LEFT, padx=2)
    zb2 = tk.Button(zoom_f, text="+", command=do_zoom_in, font=T.FONT_BTN, bg=T.CARD, fg=T.TEXT_SUB, width=2)
    zb2.pack(side=tk.LEFT, padx=2)

    
    
render_main_menu()
main.mainloop()

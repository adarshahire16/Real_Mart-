# ==================imports===================
import relay

relay.maybe_relaunch_this_script()

import sqlite3
import re
import random
import string
import os
import shutil
import time
import calendar
from tkinter import *
from tkinter import messagebox
from tkinter import ttk
from time import strftime
from datetime import date, datetime, timedelta
from tkinter import scrolledtext as tkst
from tkinter import simpledialog, filedialog
import csv
# ============================================

import db_init
import theme as T

T.check_tkinter_or_exit()

db_init.ensure_database()
db = sqlite3.connect(db_init.db_path())
cur = db.cursor()

# asset storage
img_refs = {}



user = None
passwd = None
fname = None
lname = None
logged_in_id = None

def init_vars(parent):
    global user, passwd, fname, lname
    user = StringVar(parent)
    passwd = StringVar(parent)
    fname = StringVar(parent)
    lname = StringVar(parent)

def start_admin_hub(parent_root, exit_cb):
    global root, exit_to_main, page1
    root = parent_root
    exit_to_main = exit_cb
    
    init_vars(root)
    for widget in root.winfo_children():
        widget.destroy()
        
    root.title("Real Mart · Admin")
    root.minsize(900, 560)
    T.style_root(root)
    T.setup_ttk(root)
    
    page1 = login_page(root)
    root.bind("<Return>", lambda e: page1.login(e))


def random_emp_id(stringLength):
    Digits = string.digits
    strr=''.join(random.choice(Digits) for i in range(stringLength-3))
    return ('EMP'+strr)

def valid_phone(phn):
    if re.match(r"[789]\d{9}$", phn):
        return True
    return False

def valid_aadhar(aad):
    if aad.isdigit() and len(aad)==12:
        return True
    return False

class InitialSetupPopup:
    def __init__(self, parent):
        self.win = Toplevel(parent)
        self.win.title("Quick Account Setup")
        self.win.geometry("800x900")
        self.win.configure(bg=T.BG_ROOT)
        self.win.grab_set()

        hdr = Frame(self.win, bg=T.PRIMARY_DIM, height=50)
        hdr.pack(fill=X)
        Label(hdr, text="Create First Admin Account", font=T.FONT_SECTION, bg=T.PRIMARY_DIM, fg=T.WHITE).pack(pady=12)

        card = Frame(self.win, bg=T.CARD, padx=30, pady=20)
        card.pack(fill=BOTH, expand=True, padx=20, pady=20)

        def frow(lbl, **kw):
            Label(card, text=lbl, font=T.FONT_UI_SM, bg=T.CARD, fg=T.TEXT_SUB).pack(anchor=W, pady=(10, 0))
            e = Entry(card, **kw)
            e.pack(fill=X, pady=4, ipady=6)
            T.entry_light(e)
            return e

        self.e_id = frow("Initial Admin ID")
        self.e_id.insert(0, "admin")
        self.e_name = frow("Your Name")
        self.e_pass = frow("Set Password", show="*")
        
        Label(card, text="Tip: Remember these credentials to log in.", font=T.FONT_SMALL, bg=T.CARD, fg=T.PRIMARY).pack(pady=20)

        btn = Button(card, text="Complete Setup", command=self.save)
        btn.pack(fill=X, ipady=10)
        T.btn_primary(btn)

    def save(self):
        eid, name, pw = self.e_id.get().strip(), self.e_name.get().strip(), self.e_pass.get()
        if eid and name and pw:
            try:
                cur.execute("INSERT INTO employee VALUES(?,?,?,?,?,?,?)", (eid, name, "0000000000", "Initial Setup", "000000000000", pw, "Admin"))
                db.commit()
                messagebox.showinfo("Success", "Admin account created! You can now log in.")
                self.win.destroy()
            except Exception as e:
                messagebox.showerror("Error", f"Could not create account: {e}")
        else:
            messagebox.showerror("Error", "All fields are required.")


class login_page:
    def __init__(self, top=None):
        top.geometry("1920x1080")
        top.state('zoomed')
        top.resizable(True, True)

        wrap = Frame(root, bg=T.BG_ROOT)
        wrap.place(relx=0, rely=0, relwidth=1, relheight=1)

        # Asset loading for background
        hero_img = T.load_image("hero_green.png", size=(640, 760))
        img_refs['login_hero'] = hero_img

        # Left Column (Hero)
        left_side = Frame(wrap, bg=T.PRIMARY_DIM, width=620)
        left_side.pack(side=LEFT, fill=Y)
        left_side.pack_propagate(False)

        if hero_img:
            lbl_bg = Label(left_side, image=hero_img, bg=T.PRIMARY_DIM)
            lbl_bg.place(relx=0.5, rely=0.5, anchor=CENTER)
        
        Label(
            left_side,
            text="ADMIN\nCONTROL",
            font=(T.FONT_FAMILY, 56, "bold"),
            bg=T.PRIMARY_DIM,
            fg=T.WHITE,
            justify=LEFT
        ).place(x=60, y=80)

        # Right Column (Login Card)
        right_side = Frame(wrap, bg=T.BG_ROOT)
        right_side.pack(side=LEFT, fill=BOTH, expand=True)

        card = Frame(
            right_side,
            bg=T.CARD,
            highlightthickness=1,
            highlightbackground=T.BORDER_SUBTLE,
            padx=52,
            pady=48,
        )
        card.place(relx=0.5, rely=0.5, anchor=CENTER)

        Label(
            card,
            text="Secure login",
            font=T.FONT_TITLE,
            bg=T.CARD,
            fg=T.TEXT_ON_LIGHT,
        ).pack(anchor=W)
        Label(
            card,
            text="Access your inventory and team management.",
            font=T.FONT_UI_SM,
            bg=T.CARD,
            fg=T.TEXT_SUB,
        ).pack(anchor=W, pady=(6, 32))

        Label(card, text="Employee ID", font=T.FONT_SECTION, bg=T.CARD, fg=T.TEXT_ON_LIGHT).pack(anchor=W)
        self.entry1 = Entry(card, textvariable=user, width=38)
        self.entry1.pack(anchor=W, pady=(6, 20), ipady=10)
        T.entry_light(self.entry1)

        Label(card, text="Password", font=T.FONT_SECTION, bg=T.CARD, fg=T.TEXT_ON_LIGHT).pack(anchor=W)
        self.entry2 = Entry(card, textvariable=passwd, show="*", width=38)
        self.entry2.pack(anchor=W, pady=(6, 32), ipady=10)
        T.entry_light(self.entry2)

        self.button1 = Button(card, text="Unlock dashboard", command=self.login)
        self.button1.pack(anchor=W, fill=X, ipady=14)
        T.btn_primary(self.button1)

        # Easy Setup Feature
        cur.execute("SELECT COUNT(*) FROM employee")
        if cur.fetchone()[0] == 0:
            setup_btn = Button(card, text="🚀 Setup First Admin", command=lambda: InitialSetupPopup(root))
            setup_btn.pack(anchor=W, fill=X, pady=(16, 0), ipady=10)
            T.btn_secondary(setup_btn)

        act_row = Frame(card, bg=T.CARD)
        act_row.pack(anchor=W, fill=X, pady=(20, 0))
        
        self.btn_back = Button(act_row, text="← Back to Main Menu", command=lambda: exit_to_main() if exit_to_main else None)
        self.btn_back.pack(side=LEFT)
        T.btn_ghost(self.btn_back)
        



    def login(self, Event=None):
        username = user.get()
        password = passwd.get()

        find_user = "SELECT * FROM employee WHERE emp_id = ? and password = ?"
        cur.execute(find_user, [username, password])
        results = cur.fetchall()
        if results:
            if results[0][6]=="Admin":
                # messagebox.showinfo("Login Page", "The login is successful.")
                page1.entry1.delete(0, END)
                page1.entry2.delete(0, END)

                
                global page2
                try:
                    root.unbind("<Return>")
                except Exception: pass
                for widget in root.winfo_children():
                    widget.destroy()
                global adm, logged_in_id
                adm = root
                logged_in_id = results[0][0]
                page2 = Admin_Page(adm)
                #page2.time()
                
                
            else:
                messagebox.showerror("Oops!!", "You are not an admin.")

        else:
            messagebox.showerror("Error", "Incorrect username or password.")
            page1.entry2.delete(0, END)

    
def exitt():
    sure = messagebox.askyesno("Exit","Are you sure you want to exit to main menu?", parent=root)
    if sure == True:
        try:
            root.unbind("<Return>")
        except Exception:
            pass
        if exit_to_main:
            exit_to_main()

def force_logout():
    global logged_in_id
    logged_in_id = None
    try:
        root.unbind("<Return>")
    except Exception:
        pass
    if exit_to_main:
        exit_to_main()

def inventory():
    global page3
    for widget in root.winfo_children():
        widget.destroy()
    global inv
    inv = root
    page3 = Inventory(inv)
    page3.time()

def sales_analytics():
    for widget in root.winfo_children():
        widget.destroy()
    global page_sales
    page_sales = Sales_Dashboard_Page(root)
    page_sales.time()
    
    


def employee():
    global page5
    for widget in root.winfo_children():
        widget.destroy()
    global emp
    emp = root
    page5 = Employee(emp)
    page5.time()

def secure_qr_config():
    for widget in root.winfo_children():
        widget.destroy()
    global pg_qr
    pg_qr = Payment_Config_Page(root)
    pg_qr.time()
    
    


def invoices():
    for widget in root.winfo_children():
        widget.destroy()
    global invoice
    invoice = root
    page7 = Invoice(invoice)
    page7.time()

def perishables():
    for widget in root.winfo_children():
        widget.destroy()
    global page_peri
    page_peri = Perishable_Tracker_Page(root)
    page_peri.time()
    
    

def about():
    parent = root
    if "adm" in globals():
        try:
            if adm.winfo_exists():
                parent = adm
        except Exception:
            pass
    messagebox.showinfo(
        "About",
        "Adarsh & Rushikesh Project",
        parent=parent,
    )



class Admin_Page:
    def __init__(self, top=None):
        top.geometry("1920x1080")
        top.state('zoomed')
        top.minsize(1080, 720)
        top.resizable(True, True)
        top.title("Real Mart · Premium Admin Dashboard")
        adm.configure(bg=T.BG_ROOT)

        # Assets
        leaf_ico = T.load_image("leaf_icon.png", size=(120, 120))
        img_refs['hub_leaf'] = leaf_ico

        hdr = Frame(adm, bg=T.PRIMARY_DIM, height=84)
        hdr.pack(fill=X)
        hdr.pack_propagate(False)
        hb = Frame(hdr, bg=T.PRIMARY_DIM)
        hb.pack(fill=BOTH, expand=True, padx=40, pady=20)

        Label(
            hb,
            text="ADMIN HUB",
            font=T.FONT_SECTION,
            bg=T.PRIMARY_DIM,
            fg=T.WHITE,
        ).pack(side=LEFT)

        self.button1 = Button(hb, text="Sign out", command=self.Logout)
        self.button1.pack(side=RIGHT)
        T.btn_secondary(self.button1)
        self.button1.configure(bg=T.CARD, fg=T.PRIMARY_DIM, highlightthickness=0, borderwidth=0, padx=20)
        
        def z_out():
            T.update_zoom(-1)
            T.setup_ttk(adm)
            for widget in root.winfo_children(): widget.destroy()
            global page2
            page2 = Admin_Page(adm)
        def z_in():
            T.update_zoom(1)
            T.setup_ttk(adm)
            for widget in root.winfo_children(): widget.destroy()
            global page2
            page2 = Admin_Page(adm)
            
        z2 = Button(hb, text="+", command=z_in, width=3)
        z2.pack(side=RIGHT, padx=(0,10))
        T.btn_secondary(z2)
        z1 = Button(hb, text="-", command=z_out, width=3)
        z1.pack(side=RIGHT, padx=(10,4))
        T.btn_secondary(z1)

        body = Frame(adm, bg=T.BG_ROOT)
        body.pack(fill=BOTH, expand=True, padx=60, pady=44)

        # Left Info Bar - Responsive Width
        info_bar = Frame(body, bg=T.CARD, highlightthickness=1, highlightbackground=T.BORDER_SUBTLE, padx=32, pady=32)
        info_bar.pack(side=LEFT, fill=Y, padx=(0, 32))
        info_bar.configure(width=340)
        info_bar.pack_propagate(False)

        if leaf_ico:
            Label(info_bar, image=leaf_ico, bg=T.CARD).pack(pady=(0, 32))

        Label(info_bar, text="System Snapshot", font=T.FONT_SECTION, bg=T.CARD, fg=T.PRIMARY_DIM).pack(anchor=W)
        Label(info_bar, text="Market Health: Excellent", font=T.FONT_UI, bg=T.CARD, fg=T.TEXT_SUB).pack(anchor=W, pady=(12, 6))
        Label(info_bar, text="Active Session: Admin", font=T.FONT_UI, bg=T.CARD, fg=T.TEXT_SUB).pack(anchor=W)
        
        Frame(info_bar, bg=T.BORDER_SUBTLE, height=1).pack(fill=X, pady=32)
        Label(info_bar, text="Management Tip:", font=(T.FONT_FAMILY, 10, "bold"), bg=T.CARD, fg=T.PRIMARY_DIM).pack(anchor=W)
        Label(info_bar, text="Rotate stock effectively to minimize waste and maximize freshness.", font=T.FONT_UI, bg=T.CARD, fg=T.TEXT_SUB, wraplength=270, justify=LEFT).pack(anchor=W, pady=(6, 0))

        # Main Module Grid - Responsive
        main_area = Frame(body, bg=T.BG_ROOT)
        main_area.pack(side=LEFT, fill=BOTH, expand=True)

        Label(
            main_area,
            text="Core Operations",
            font=T.FONT_TITLE,
            bg=T.BG_ROOT,
            fg=T.TEXT_ON_LIGHT,
        ).pack(anchor=W)
        Label(
            main_area,
            text="Centralized control for inventory, analytics, and team management.",
            font=T.FONT_UI,
            bg=T.BG_ROOT,
            fg=T.TEXT_MUTED,
        ).pack(anchor=W, pady=(8, 40))

        tiles = Frame(main_area, bg=T.BG_ROOT)
        tiles.pack(fill=BOTH, expand=True)

        def tile(parent, title, subtitle, cmd):
            f = Frame(
                parent,
                bg=T.CARD,
                highlightthickness=1,
                highlightbackground=T.WOOD_BORDER,
                padx=32,
                pady=40,
            )
            Label(f, text=title, font=T.FONT_SECTION, bg=T.CARD, fg=T.TEXT_ON_LIGHT).pack(anchor=W)
            Label(f, text=subtitle, font=T.FONT_UI_SM, bg=T.CARD, fg=T.TEXT_SUB).pack(anchor=W, pady=(12, 32))
            b = Button(f, text="Open Portal", command=cmd)
            b.pack(side=BOTTOM, fill=X, ipady=8)
            T.btn_primary(b)
            return f

        tile(tiles, "Inventory Control", "Catalog, stock levels & pricing.", inventory).grid(row=0, column=0, padx=(0, 20), pady=(0, 20), sticky=NSEW)
        tile(tiles, "Staff Management", "Team profiles & permissions.", employee).grid(row=0, column=1, padx=(0, 0), pady=(0, 20), sticky=NSEW)
        tile(tiles, "Transaction History", "Billing audits & receipts.", invoices).grid(row=1, column=0, padx=(0, 20), pady=(0, 20), sticky=NSEW)
        tile(tiles, "Sales Intelligence", "Performance & trend reports.", sales_analytics).grid(row=1, column=1, padx=(0, 0), pady=(0, 20), sticky=NSEW)
        tile(tiles, "POS Configuration", "Payment gateways & system.", secure_qr_config).grid(row=2, column=0, padx=(0, 20), pady=(0, 0), sticky=NSEW)
        tile(tiles, "System Info", "Version & support.", about).grid(row=2, column=1, padx=(0, 0), pady=(0, 0), sticky=NSEW)

        tiles.columnconfigure(0, weight=1)
        tiles.columnconfigure(1, weight=1)
        tiles.rowconfigure(0, weight=1)
        tiles.rowconfigure(1, weight=1)
        tiles.rowconfigure(2, weight=1)

    def Logout(self):
        exitt()


class Inventory:
    def __init__(self, top=None):
        top.geometry("1920x1080")
        top.state('zoomed')
        top.minsize(1100, 720)
        top.resizable(True, True)
        top.title("Inventory · Real Mart")
        inv.configure(bg=T.BG_ROOT)

        # Asset
        inv_img = T.load_image("inv_deco.png", size=(320, 600))
        img_refs['inv_deco'] = inv_img
        hdr = Frame(inv, bg=T.PRIMARY_DIM, height=64)
        hdr.pack(fill=X)
        hdr.pack_propagate(False)
        hr = Frame(hdr, bg=T.PRIMARY_DIM)
        hr.pack(fill=BOTH, expand=True, padx=24, pady=12)
        self.message = Label(
            hr,
            text="INVENTORY CATALOGUE",
            font=T.FONT_SECTION,
            bg=T.PRIMARY_DIM,
            fg=T.WHITE,
        )
        self.message.pack(side=LEFT)
        self.clock = Label(hr, text="", font=T.FONT_UI, bg=T.PRIMARY_DIM, fg=T.WHITE)
        self.clock.pack(side=RIGHT)

        body = Frame(inv, bg=T.BG_ROOT)
        body.pack(fill=BOTH, expand=True, padx=24, pady=24)

        sidebar = Frame(body, bg=T.BG_PANEL, padx=24, pady=24)
        sidebar.pack(side=LEFT, fill=Y, padx=(0, 24))
        sidebar.configure(width=340)
        sidebar.pack_propagate(False)

        if inv_img:
            Label(sidebar, image=inv_img, bg=T.BG_PANEL).pack(pady=(0, 24))

        Label(
            sidebar,
            text="Operations",
            font=T.FONT_SECTION,
            bg=T.BG_PANEL,
            fg=T.TEXT_ON_LIGHT,
        ).pack(anchor=W, pady=(0, 16))
        self.button3 = Button(sidebar, text="+ New Product", command=self.add_product)
        self.button3.pack(fill=X, pady=6, ipady=4)
        T.btn_primary(self.button3)
        self.button4 = Button(sidebar, text="Update selected", command=self.update_product)
        self.button4.pack(fill=X, pady=6, ipady=4)
        T.btn_secondary(self.button4)
        self.button4.configure(state=DISABLED)
        
        self.button_import = Button(sidebar, text="Import CSV catalog", command=self.import_csv)
        self.button_import.pack(fill=X, pady=6, ipady=4)
        T.btn_secondary(self.button_import)

        self.button5 = Button(sidebar, text="Delete selected", command=self.delete_product)
        self.button5.pack(fill=X, pady=6, ipady=4)
        T.btn_secondary(self.button5)
        self.button5.configure(state=DISABLED)

        Label(
            sidebar,
            text="Search Catalog",
            font=T.FONT_SECTION,
            bg=T.BG_PANEL,
            fg=T.TEXT_ON_LIGHT,
        ).pack(anchor=W, pady=(24, 12))
        sf = Frame(sidebar, bg=T.BG_PANEL)
        sf.pack(fill=X)
        self.entry1 = Entry(sf)
        self.entry1.pack(side=LEFT, fill=X, expand=True, ipady=10)
        T.entry_light(self.entry1)
        self.button1 = Button(sf, text="Find", command=self.search_product)
        self.button1.pack(side=LEFT, padx=(10, 0))
        T.btn_primary(self.button1)

        self.button6 = Button(sidebar, text="Dashboard HUB", command=self.Exit)
        self.button6.pack(side=BOTTOM, fill=X, pady=(20, 0), ipady=6)
        T.btn_secondary(self.button6)

        self.button2 = Button(sidebar, text="Logout (exit admin)", command=self.Logout)
        self.button2.pack(side=BOTTOM, fill=X, pady=(8, 0))
        T.btn_ghost(self.button2)
        self.button2.configure(bg=T.BG_PANEL, fg=T.TEXT_MUTED)

        main = Frame(body, bg=T.BG_ROOT)
        main.pack(side=LEFT, fill=BOTH, expand=True)

        Label(
            main,
            text="Stock overview",
            font=T.FONT_SECTION,
            bg=T.BG_ROOT,
            fg=T.TEXT_ON_LIGHT,
        ).pack(anchor=W, pady=(0, 8))

        tree_wrap = Frame(
            main,
            bg=T.CARD,
            highlightthickness=1,
            highlightbackground=T.BORDER_SUBTLE,
        )
        tree_wrap.pack(fill=BOTH, expand=True)
        tree_wrap.rowconfigure(0, weight=1)
        tree_wrap.columnconfigure(0, weight=1)

        self.scrollbarx = Scrollbar(tree_wrap, orient=HORIZONTAL, bg=T.CARD)
        self.scrollbary = Scrollbar(tree_wrap, orient=VERTICAL, bg=T.CARD)
        self.tree = ttk.Treeview(
            tree_wrap,
            style="RM.Treeview",
            yscrollcommand=self.scrollbary.set,
            xscrollcommand=self.scrollbarx.set,
            selectmode="extended",
        )
        self.tree.grid(row=0, column=0, sticky=NSEW)
        self.scrollbary.grid(row=0, column=1, sticky=NS)
        self.scrollbarx.grid(row=1, column=0, sticky=EW)

        self.tree.bind("<<TreeviewSelect>>", self.on_tree_select)

        self.scrollbary.configure(command=self.tree.yview)
        self.scrollbarx.configure(command=self.tree.xview)

        self.tree.configure(
            columns=(
                "Product ID",
                "Name",
                "Category",
                "In Stock",
                "MRP",
                "Cost Price",
                "Vendor No.",
                "Expiry Date",
            )
        )

        for col in self.tree["columns"]:
            self.tree.heading(col, text=col, anchor=W)
            self.tree.column(col, stretch=True, minwidth=100)
        
        self.tree.column("Product ID", width=120)
        self.tree.column("Name", width=300)
        self.tree.column("Category", width=160)
        self.tree.column("In Stock", width=120, anchor=E)
        self.tree.column("MRP", width=120, anchor=E)
        self.tree.column("Cost Price", width=120, anchor=E)
        self.tree.heading("In Stock", text="In Stock", anchor=W)
        self.tree.heading("MRP", text="MRP", anchor=W)
        self.tree.heading("Cost Price", text="Cost Price", anchor=W)
        self.tree.heading("Vendor No.", text="Vendor No.", anchor=W)
        self.tree.heading("Expiry Date", text="Expiry Date", anchor=W)

        self.tree.column("#0", stretch=NO, minwidth=0, width=0)
        self.tree.column("#1", stretch=NO, minwidth=0, width=80)
        self.tree.column("#2", stretch=NO, minwidth=0, width=260)
        self.tree.column("#3", stretch=NO, minwidth=0, width=120)
        self.tree.column("#4", stretch=NO, minwidth=0, width=80)
        self.tree.column("#5", stretch=NO, minwidth=0, width=80)
        self.tree.column("#6", stretch=NO, minwidth=0, width=80)
        self.tree.column("#7", stretch=NO, minwidth=0, width=100)
        self.tree.column("#8", stretch=NO, minwidth=0, width=100)

        self.DisplayData()
        
    def import_csv(self):
        path = filedialog.askopenfilename(title="Select Inventory CSV", filetypes=[("CSV Files", "*.csv")])
        if not path:
            return
            
        try:
            with open(path, mode='r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                expected_cols = ["Product ID", "Name", "Category", "Stock", "MRP", "Cost Price", "Vendor No", "Expiry Date"]
                
                # Check headers (basic validation)
                if not all(col in reader.fieldnames for col in expected_cols):
                    messagebox.showerror("Error", f"Invalid CSV format. Please use the headers:\n{', '.join(expected_cols)}", parent=inv)
                    return
                
                # SELF-REPAIR: Ensure table exists before starting
                cur.execute("""
                    CREATE TABLE IF NOT EXISTS raw_inventory (
                        product_id INTEGER PRIMARY KEY AUTOINCREMENT,
                        product_name TEXT NOT NULL,
                        product_cat TEXT NOT NULL,
                        product_subcat TEXT NOT NULL,
                        stock INTEGER NOT NULL,
                        mrp REAL NOT NULL,
                        cost_price REAL NOT NULL,
                        vendor_phn TEXT,
                        expiry_date TEXT DEFAULT 'N/A'
                    )
                """)
                
                count = 0
                for i, row in enumerate(reader, 1):
                    # Column mapping: product_id, product_name, product_cat, product_subcat, stock, mrp, cost_price, vendor_phn, expiry_date
                    pid_raw = row["Product ID"].strip()
                    name = row["Name"].strip()
                    cat = row["Category"].strip()
                    stock_raw = row["Stock"].strip()
                    mrp_raw = row["MRP"].strip()
                    cp_raw = row["Cost Price"].strip()
                    vphn = row["Vendor No"].strip()
                    expiry = row["Expiry Date"].strip()
                    
                    if not pid_raw or not name: continue
                    
                    try:
                        # Database requires INTEGER for product_id
                        pid = int(pid_raw)
                        stock = int(stock_raw) if stock_raw else 0
                        mrp = float(mrp_raw) if mrp_raw else 0.0
                        cp = float(cp_raw) if cp_raw else 0.0
                    except ValueError:
                        messagebox.showerror("Invalid Data", f"Row {i}: IDs and Stock must be numbers. Please check your CSV.", parent=inv)
                        return
                    
                    # Store as "N/A" if no expiry
                    expiry = expiry if expiry else "N/A"
                    
                    # UPSERT into database (raw_inventory has 9 columns)
                    q = "INSERT OR REPLACE INTO raw_inventory(product_id, product_name, product_cat, product_subcat, stock, mrp, cost_price, vendor_phn, expiry_date) VALUES(?,?,?,?,?,?,?,?,?)"
                    cur.execute(q, [pid, name, cat, "", stock, mrp, cp, vphn, expiry])
                    count += 1
                
                db.commit()
                messagebox.showinfo("Success", f"Successfully imported {count} products from CSV.", parent=inv)
                self.DisplayData()
        except Exception as e:
            messagebox.showerror("Import Failed (Fixed Version v2)", f"An error occurred: {e}", parent=inv)

    def DisplayData(self):
        self.tree.delete(*self.tree.get_children())
        cur.execute("SELECT * FROM raw_inventory")
        fetch = cur.fetchall()
        for data in fetch:
            self.tree.insert(
                "",
                "end",
                values=(
                    data[0],
                    data[1],
                    data[2],
                    data[4],
                    data[5],
                    data[6],
                    data[7],
                    data[8],
                ),
            )

    def search_product(self):
        val = []
        for i in self.tree.get_children():
            val.append(i)
            for j in self.tree.item(i)["values"]:
                val.append(j)

        try:
            to_search = int(self.entry1.get())
        except ValueError:
            messagebox.showerror("Oops!!", "Invalid Product Id.", parent=inv)
        else:
            for search in val:
                if search==to_search:
                    self.tree.selection_set(val[val.index(search)-1])
                    self.tree.focus(val[val.index(search)-1])
                    messagebox.showinfo("Success!!", "Product ID: {} found.".format(self.entry1.get()), parent=inv)
                    break
            else: 
                messagebox.showerror("Oops!!", "Product ID: {} not found.".format(self.entry1.get()), parent=inv)
    
    sel = []
    def on_tree_select(self, Event):
        self.sel.clear()
        for i in self.tree.selection():
            if i not in self.sel:
                self.sel.append(i)
        
        if len(self.sel) == 1:
            self.button4.configure(state=NORMAL)
            self.button5.configure(state=NORMAL)
        elif len(self.sel) > 1:
            self.button4.configure(state=DISABLED)
            self.button5.configure(state=NORMAL)
        else:
            self.button4.configure(state=DISABLED)
            self.button5.configure(state=DISABLED)

    def delete_product(self):
        val = []
        to_delete = []

        if len(self.sel)!=0:
            sure = messagebox.askyesno("Confirm", "Are you sure you want to delete selected products?", parent=inv)
            if sure == True:
                for i in self.sel:
                    for j in self.tree.item(i)["values"]:
                        val.append(j)
                
                for j in range(len(val)):
                    if j % 8 == 0:
                        to_delete.append(val[j])
                
                for k in to_delete:
                    delete = "DELETE FROM raw_inventory WHERE product_id = ?"
                    cur.execute(delete, [k])
                    db.commit()

                messagebox.showinfo("Success!!", "Products deleted from database.", parent=inv)
                self.sel.clear()
                self.tree.delete(*self.tree.get_children())

                self.DisplayData()
        else:
            messagebox.showerror("Error!!","Please select a product.", parent=inv)

    def update_product(self):
        if len(self.sel)==1:
            global valll
            valll = []
            for i in self.sel:
                for j in self.tree.item(i)["values"]:
                    valll.append(j)

            for widget in root.winfo_children():
                widget.destroy()
            global p_update
            p_update = root
            page9 = Update_Product(p_update)
            page9.time()
            
            page9.entry1.insert(0, valll[1])
            page9.entry2.insert(0, valll[2])
            page9.entry3.insert(0, valll[3])
            page9.entry4.insert(0, valll[4])
            page9.entry7.insert(0, valll[5])
            page9.entry8.insert(0, valll[6])
            page9.entry_exp.insert(0, valll[7])

            

        elif len(self.sel)==0:
            messagebox.showerror("Error","Please choose a product to update.", parent=inv)
        else:
            messagebox.showerror("Error","Can only update one product at a time.", parent=inv)

    

    def add_product(self):
        global page4
        for widget in root.winfo_children():
            widget.destroy()
        global p_add
        p_add = root
        page4 = add_product(p_add)
        page4.time()
        

    def time(self):
        string = strftime("%H:%M:%S %p")
        self.clock.config(text=string)
        self.clock.after(1000, self.time)

    def Exit(self):
        sure = messagebox.askyesno("Exit","Are you sure you want to return to Admin panel?", parent=inv)
        if sure == True:
            for widget in root.winfo_children():
                widget.destroy()
            global page2
            page2 = Admin_Page(root)

    def ex2(self):
        sure = messagebox.askyesno("Exit","Are you sure you want to return to inventory?", parent=p_update)
        if sure == True:
            for widget in root.winfo_children():
                widget.destroy()
            global page3
            page3 = Inventory(root)
            page3.DisplayData()
             


    def Logout(self):
        sure = messagebox.askyesno("Logout", "Are you sure you want to logout?", parent=inv)
        if sure == True:
            for widget in root.winfo_children():
                widget.destroy()
            global page1
            page1 = login_page(root)
            root.bind("<Return>", lambda e: page1.login(e))


class add_product:
    def __init__(self, top=None):
        top.geometry("1920x1080")
        top.state('zoomed')
        top.minsize(720, 520)
        top.resizable(True, True)
        top.title("Add product · Real Mart")
        p_add.configure(bg=T.BG_ROOT)
        T.setup_ttk(p_add)

        hdr = Frame(p_add, bg=T.PRIMARY_DIM, height=64)
        hdr.pack(fill=X)
        hdr.pack_propagate(False)
        hc = Frame(hdr, bg=T.PRIMARY_DIM)
        hc.pack(fill=BOTH, expand=True, padx=24, pady=12)
        Label(hc, text="Catalogue Management", font=T.FONT_SECTION, bg=T.PRIMARY_DIM, fg=T.WHITE).pack(side=LEFT)
        self.clock = Label(hc, text="", font=T.FONT_UI, bg=T.PRIMARY_DIM, fg=T.WHITE)
        self.clock.pack(side=RIGHT)

        wrap = Frame(p_add, bg=T.BG_ROOT)
        wrap.pack(fill=BOTH, expand=True, padx=40, pady=32)

        card = Frame(
            wrap,
            bg=T.CARD,
            highlightthickness=2,
            highlightbackground=T.PRIMARY_DIM,
            padx=32,
            pady=32,
        )
        card.pack(fill=BOTH, expand=True)

        Label(
            card,
            text="Product name",
            font=T.FONT_SECTION,
            bg=T.CARD,
            fg=T.TEXT_ON_LIGHT,
        ).pack(anchor=W)
        self.entry1 = Entry(card)
        self.entry1.pack(fill=X, pady=(6, 12), ipady=8)
        T.entry_light(self.entry1)

        Label(card, text="Category", font=T.FONT_UI_SM, bg=T.CARD, fg=T.TEXT_SUB, anchor=W).pack(
            fill=X, pady=(6, 0)
        )
        self.entry2 = Entry(card)
        self.entry2.pack(fill=X, pady=(4, 12), ipady=6)
        T.entry_light(self.entry2)

        self.r2 = p_add.register(self.testint)
        row3 = Frame(card, bg=T.CARD)
        row3.pack(fill=X, pady=6)
        Label(row3, text="Stock qty", font=T.FONT_UI_SM, bg=T.CARD, fg=T.TEXT_SUB, width=16, anchor=W).pack(
            side=LEFT
        )
        self.entry3 = Entry(row3, validate="key", validatecommand=(self.r2, "%P"))
        self.entry3.pack(side=LEFT, fill=X, expand=True, ipady=6)
        T.entry_light(self.entry3)
        Label(row3, text="MRP", font=T.FONT_UI_SM, bg=T.CARD, fg=T.TEXT_SUB, width=12, anchor=W).pack(
            side=LEFT, padx=(16, 0)
        )
        self.entry4 = Entry(row3)
        self.entry4.pack(side=LEFT, fill=X, expand=True, ipady=6)
        T.entry_light(self.entry4)

        row4 = Frame(card, bg=T.CARD)
        row4.pack(fill=X, pady=6)
        Label(row4, text="Cost price", font=T.FONT_UI_SM, bg=T.CARD, fg=T.TEXT_SUB, width=16, anchor=W).pack(
            side=LEFT
        )
        self.entry7 = Entry(row4)
        self.entry7.pack(side=LEFT, fill=X, expand=True, ipady=6)
        T.entry_light(self.entry7)
        Label(row4, text="Vendor phone", font=T.FONT_UI_SM, bg=T.CARD, fg=T.TEXT_SUB, width=12, anchor=W).pack(
            side=LEFT, padx=(16, 0)
        )
        self.entry8 = Entry(row4, validate="key", validatecommand=(self.r2, "%P"))
        self.entry8.pack(side=LEFT, fill=X, expand=True, ipady=6)
        T.entry_light(self.entry8)

        # Expiry Date field
        Label(card, text="Expiry Date (YYYY-MM-DD or N/A)", font=T.FONT_UI_SM, bg=T.CARD, fg=T.TEXT_SUB, anchor=W).pack(fill=X, pady=(8, 0))
        eform = Frame(card, bg=T.CARD)
        eform.pack(fill=X, pady=(4, 0))
        self.entry_exp = Entry(eform)
        self.entry_exp.pack(side=LEFT, fill=X, expand=True, ipady=6)
        self.entry_exp.insert(0, "N/A")
        T.entry_light(self.entry_exp)
        
        cal_btn = Button(eform, text="📅", font=("Segoe UI Symbol", 12), bg=T.WHITE, fg=T.PRIMARY, relief=FLAT, command=lambda: DatePickerPopup(self.entry_exp))
        cal_btn.pack(side=LEFT, padx=(8, 0))

        btns = Frame(card, bg=T.CARD)
        btns.pack(fill=X, pady=(24, 0))
        self.button1 = Button(btns, text="Add to inventory", command=self.add)
        self.button1.pack(side=LEFT, padx=(0, 12))
        T.btn_primary(self.button1)
        self.button2 = Button(btns, text="Clear form", command=self.clearr)
        self.button2.pack(side=LEFT, padx=(0, 12))
        T.btn_secondary(self.button2)
        
        self.btn_back = Button(btns, text="Back", command=self.Exit)
        self.btn_back.pack(side=LEFT)
        T.btn_ghost(self.btn_back)

    def Exit(self):
        for widget in root.winfo_children():
            widget.destroy()
        global page3
        page3 = Inventory(root)
        page3.DisplayData()

    def add(self):
        pqty = self.entry3.get()
        pcat = self.entry2.get()  
        pmrp = self.entry4.get()  
        pname = self.entry1.get()  
        pvendor = self.entry8.get()  
        pcp = self.entry7.get()
        pexp = self.entry_exp.get().strip() or "N/A"
       

        if pname.strip():
            if pcat.strip():
                if pqty:
                    if pcp:
                        try:
                            float(pcp)
                        except ValueError:
                            messagebox.showerror("Oops!", "Invalid cost price.", parent=p_add)
                        else:
                            if pmrp:
                                try:
                                    float(pmrp)
                                except ValueError:
                                    messagebox.showerror("Oops!", "Invalid MRP.", parent=p_add)
                                else:
                                    if valid_phone(pvendor):
                                        sql_insert = "INSERT INTO raw_inventory(product_name, product_cat, product_subcat, stock, mrp, cost_price, vendor_phn, expiry_date) VALUES(?,?,?,?,?,?,?,?)"
                                        cur.execute(
                                            sql_insert,
                                            [pname.strip(), pcat.strip(), "", int(pqty), float(pmrp), float(pcp), pvendor.strip(), pexp],
                                        )
                                        db.commit()
                                        messagebox.showinfo("Success!!", "Product successfully added in inventory.", parent=p_add)
                                        for widget in root.winfo_children():
                                            widget.destroy()
                                        global page3
                                        page3 = Inventory(root)
                                        page3.DisplayData()
                                    else:
                                        messagebox.showerror("Oops!", "Invalid phone number.", parent=p_add)
                            else:
                                messagebox.showerror("Oops!", "Please enter MRP.", parent=p_add)
                    else:
                        messagebox.showerror("Oops!", "Please enter product cost price.", parent=p_add)
                else:
                    messagebox.showerror("Oops!", "Please enter product quantity.", parent=p_add)
            else:
                messagebox.showerror("Oops!", "Please enter product category.", parent=p_add)
        else:
            messagebox.showerror("Oops!", "Please enter product name", parent=p_add)

    def clearr(self):
        self.entry1.delete(0, END)
        self.entry2.delete(0, END)
        self.entry3.delete(0, END)
        self.entry4.delete(0, END)
        self.entry7.delete(0, END)
        self.entry8.delete(0, END)

    def testint(self, val):
        if val.isdigit():
            return True
        elif val == "":
            return True
        return False

    def time(self):
        string = strftime("%H:%M:%S %p")
        self.clock.config(text=string)
        self.clock.after(1000, self.time)


class Update_Product:
    def __init__(self, top=None):
        top.geometry("1920x1080")
        top.state('zoomed')
        top.minsize(720, 520)
        top.resizable(True, True)
        top.title("Update product · Real Mart")
        p_update.configure(bg=T.BG_ROOT)
        T.setup_ttk(p_update)

        hdr = Frame(p_update, bg=T.PRIMARY_DIM, height=64)
        hdr.pack(fill=X)
        hdr.pack_propagate(False)
        hc = Frame(hdr, bg=T.PRIMARY_DIM)
        hc.pack(fill=BOTH, expand=True, padx=24, pady=12)
        Label(hc, text="Product Resolution", font=T.FONT_SECTION, bg=T.PRIMARY_DIM, fg=T.WHITE).pack(side=LEFT)
        self.clock = Label(hc, text="", font=T.FONT_UI, bg=T.PRIMARY_DIM, fg=T.WHITE)
        self.clock.pack(side=RIGHT)

        wrap = Frame(p_update, bg=T.BG_ROOT)
        wrap.pack(fill=BOTH, expand=True, padx=40, pady=32)

        card = Frame(
            wrap,
            bg=T.CARD,
            highlightthickness=2,
            highlightbackground=T.PRIMARY_DIM,
            padx=32,
            pady=32,
        )
        card.pack(fill=BOTH, expand=True)

        Label(
            card,
            text="Product name",
            font=T.FONT_SECTION,
            bg=T.CARD,
            fg=T.TEXT_ON_LIGHT,
        ).pack(anchor=W)
        self.entry1 = Entry(card)
        self.entry1.pack(fill=X, pady=(6, 12), ipady=8)
        T.entry_light(self.entry1)

        Label(card, text="Category", font=T.FONT_UI_SM, bg=T.CARD, fg=T.TEXT_SUB, anchor=W).pack(
            fill=X, pady=(6, 0)
        )
        self.entry2 = Entry(card)
        self.entry2.pack(fill=X, pady=(4, 12), ipady=6)
        T.entry_light(self.entry2)

        self.r2 = p_update.register(self.testint)
        row3 = Frame(card, bg=T.CARD)
        row3.pack(fill=X, pady=6)
        Label(row3, text="Stock qty", font=T.FONT_UI_SM, bg=T.CARD, fg=T.TEXT_SUB, width=16, anchor=W).pack(
            side=LEFT
        )
        self.entry3 = Entry(row3, validate="key", validatecommand=(self.r2, "%P"))
        self.entry3.pack(side=LEFT, fill=X, expand=True, ipady=6)
        T.entry_light(self.entry3)
        Label(row3, text="MRP", font=T.FONT_UI_SM, bg=T.CARD, fg=T.TEXT_SUB, width=12, anchor=W).pack(
            side=LEFT, padx=(16, 0)
        )
        self.entry4 = Entry(row3)
        self.entry4.pack(side=LEFT, fill=X, expand=True, ipady=6)
        T.entry_light(self.entry4)

        row4 = Frame(card, bg=T.CARD)
        row4.pack(fill=X, pady=6)
        Label(row4, text="Cost price", font=T.FONT_UI_SM, bg=T.CARD, fg=T.TEXT_SUB, width=16, anchor=W).pack(
            side=LEFT
        )
        self.entry7 = Entry(row4)
        self.entry7.pack(side=LEFT, fill=X, expand=True, ipady=6)
        T.entry_light(self.entry7)
        Label(row4, text="Vendor phone", font=T.FONT_UI_SM, bg=T.CARD, fg=T.TEXT_SUB, width=12, anchor=W).pack(
            side=LEFT, padx=(16, 0)
        )
        self.entry8 = Entry(row4, validate="key", validatecommand=(self.r2, "%P"))
        self.entry8.pack(side=LEFT, fill=X, expand=True, ipady=6)
        T.entry_light(self.entry8)

        # Expiry Date field
        Label(card, text="Expiry Date (YYYY-MM-DD or N/A)", font=T.FONT_UI_SM, bg=T.CARD, fg=T.TEXT_SUB, anchor=W).pack(fill=X, pady=(8, 0))
        eform = Frame(card, bg=T.CARD)
        eform.pack(fill=X, pady=(4, 0))
        self.entry_exp = Entry(eform)
        self.entry_exp.pack(side=LEFT, fill=X, expand=True, ipady=6)
        T.entry_light(self.entry_exp)

        cal_btn = Button(eform, text="📅", font=("Segoe UI Symbol", 12), bg=T.WHITE, fg=T.PRIMARY, relief=FLAT, command=lambda: DatePickerPopup(self.entry_exp))
        cal_btn.pack(side=LEFT, padx=(8, 0))

        btns = Frame(card, bg=T.CARD)
        btns.pack(fill=X, pady=(24, 0))
        self.button1 = Button(btns, text="Save changes", command=self.update)
        self.button1.pack(side=LEFT, padx=(0, 12))
        T.btn_primary(self.button1)
        self.button2 = Button(btns, text="Clear form", command=self.clearr)
        self.button2.pack(side=LEFT, padx=(0, 12))
        T.btn_secondary(self.button2)

        self.btn_back = Button(btns, text="Back", command=self.Exit)
        self.btn_back.pack(side=LEFT)
        T.btn_ghost(self.btn_back)

    def Exit(self):
        for widget in root.winfo_children():
            widget.destroy()
        global page3
        page3 = Inventory(root)

    def update(self):
        pqty = self.entry3.get()
        pcat = self.entry2.get()  
        pmrp = self.entry4.get()  
        pname = self.entry1.get()  
        pvendor = self.entry8.get()  
        pcp = self.entry7.get()
        pexp = self.entry_exp.get().strip() or "N/A"
       

        if pname.strip():
            if pcat.strip():
                if pqty:
                    if pcp:
                        try:
                            float(pcp)
                        except ValueError:
                            messagebox.showerror("Oops!", "Invalid cost price.", parent=p_update)
                        else:
                            if pmrp:
                                try:
                                    float(pmrp)
                                except ValueError:
                                    messagebox.showerror("Oops!", "Invalid MRP.", parent=p_update)
                                else:
                                    if valid_phone(pvendor):
                                        product_id = valll[0]
                                        update = (
                                            "UPDATE raw_inventory SET product_name = ?, product_cat = ?, product_subcat = ?, stock = ?, mrp = ?, cost_price = ?, vendor_phn = ?, expiry_date = ? WHERE product_id = ?"
                                        )
                                        cur.execute(
                                            update,
                                            [pname, pcat, "", int(pqty), float(pmrp), float(pcp), pvendor, pexp, product_id],
                                        )
                                        db.commit()
                                        messagebox.showinfo("Success!!", "Product successfully updated in inventory.", parent=p_update)
                                        valll.clear()
                                        Inventory.sel.clear()
                                        self.Exit()
                                    else:
                                        messagebox.showerror("Oops!", "Invalid phone number.", parent=p_update)
                            else:
                                messagebox.showerror("Oops!", "Please enter MRP.", parent=p_update)
                    else:
                        messagebox.showerror("Oops!", "Please enter product cost price.", parent=p_update)
                else:
                    messagebox.showerror("Oops!", "Please enter product quantity.", parent=p_update)
            else:
                messagebox.showerror("Oops!", "Please enter product category.", parent=p_update)
        else:
            messagebox.showerror("Oops!", "Please enter product name", parent=p_update)

    def clearr(self):
        self.entry1.delete(0, END)
        self.entry2.delete(0, END)
        self.entry3.delete(0, END)
        self.entry4.delete(0, END)
        self.entry7.delete(0, END)
        self.entry8.delete(0, END)

    def testint(self, val):
        if val.isdigit():
            return True
        elif val == "":
            return True
        return False

    def time(self):
        string = strftime("%H:%M:%S %p")
        self.clock.config(text=string)
        self.clock.after(1000, self.time)
    


class Employee:
    def __init__(self, top=None):
        top.geometry("1920x1080")
        top.state('zoomed')
        top.minsize(1100, 720)
        top.resizable(True, True)
        top.title("Team Management · Real Mart")
        emp.configure(bg=T.BG_ROOT)

        # Asset
        team_img = T.load_image("team_deco.png", size=(320, 600))
        img_refs['team_deco'] = team_img

        hdr = Frame(emp, bg=T.PRIMARY_DIM, height=64)
        hdr.pack(fill=X)
        hdr.pack_propagate(False)
        hr = Frame(hdr, bg=T.PRIMARY_DIM)
        hr.pack(fill=BOTH, expand=True, padx=24, pady=12)
        self.message = Label(
            hr,
            text="STAFF DIRECTORY",
            font=T.FONT_SECTION,
            bg=T.PRIMARY_DIM,
            fg=T.WHITE,
        )
        self.message.pack(side=LEFT)
        self.clock = Label(hr, text="", font=T.FONT_UI, bg=T.PRIMARY_DIM, fg=T.WHITE)
        self.clock.pack(side=RIGHT)

        body = Frame(emp, bg=T.BG_ROOT)
        body.pack(fill=BOTH, expand=True, padx=24, pady=24)

        sidebar = Frame(body, bg=T.BG_PANEL, padx=24, pady=24)
        sidebar.pack(side=LEFT, fill=Y, padx=(0, 24))
        sidebar.configure(width=340)
        sidebar.pack_propagate(False)

        if team_img:
            Label(sidebar, image=team_img, bg=T.BG_PANEL).pack(pady=(0, 24))

        Label(
            sidebar,
            text="Personnel Ops",
            font=T.FONT_SECTION,
            bg=T.BG_PANEL,
            fg=T.TEXT_ON_LIGHT,
        ).pack(anchor=W, pady=(0, 16))
        self.button3 = Button(sidebar, text="+ Hire Member", command=self.add_emp)
        self.button3.pack(fill=X, pady=6, ipady=4)
        T.btn_primary(self.button3)
        self.button4 = Button(sidebar, text="Update Profile", command=self.update_emp)
        self.button4.pack(fill=X, pady=6, ipady=4)
        T.btn_secondary(self.button4)
        self.button4.configure(state=DISABLED)

        self.button5 = Button(sidebar, text="Terminate Login", command=self.delete_emp)
        self.button5.pack(fill=X, pady=6, ipady=4)
        T.btn_secondary(self.button5)
        self.button5.configure(state=DISABLED)

        Label(
            sidebar,
            text="Staff Search",
            font=T.FONT_SECTION,
            bg=T.BG_PANEL,
            fg=T.TEXT_ON_LIGHT,
        ).pack(anchor=W, pady=(24, 12))
        sf = Frame(sidebar, bg=T.BG_PANEL)
        sf.pack(fill=X)
        self.entry1 = Entry(sf)
        self.entry1.pack(side=LEFT, fill=X, expand=True, ipady=10)
        T.entry_light(self.entry1)
        self.button1 = Button(sf, text="Search", command=self.search_emp)
        self.button1.pack(side=LEFT, padx=(10, 0))
        T.btn_primary(self.button1)

        self.button6 = Button(sidebar, text="Dashboard HUB", command=self.Exit)
        self.button6.pack(side=BOTTOM, fill=X, pady=(20, 0), ipady=6)
        T.btn_secondary(self.button6)

        main = Frame(body, bg=T.BG_ROOT)
        main.pack(side=LEFT, fill=BOTH, expand=True)

        Label(
            main,
            text="Employee records",
            font=T.FONT_SECTION,
            bg=T.BG_ROOT,
            fg=T.TEXT_ON_LIGHT,
        ).pack(anchor=W, pady=(0, 12))

        tree_wrap = Frame(
            main,
            bg=T.CARD,
            highlightthickness=1,
            highlightbackground=T.BORDER_SUBTLE,
        )
        tree_wrap.pack(fill=BOTH, expand=True)
        tree_wrap.rowconfigure(0, weight=1)
        tree_wrap.columnconfigure(0, weight=1)

        self.scrollbarx = Scrollbar(tree_wrap, orient=HORIZONTAL, bg=T.CARD)
        self.scrollbary = Scrollbar(tree_wrap, orient=VERTICAL, bg=T.CARD)
        self.tree = ttk.Treeview(
            tree_wrap,
            style="RM.Treeview",
            yscrollcommand=self.scrollbary.set,
            xscrollcommand=self.scrollbarx.set,
            selectmode="extended",
        )
        self.tree.grid(row=0, column=0, sticky=NSEW)
        self.scrollbary.grid(row=0, column=1, sticky=NS)
        self.scrollbarx.grid(row=1, column=0, sticky=EW)

        self.tree.bind("<<TreeviewSelect>>", self.on_tree_select)
        self.scrollbary.configure(command=self.tree.yview)
        self.scrollbarx.configure(command=self.tree.xview)

        self.tree.configure(
            columns=(
                "Employee ID",
                "Employee Name",
                "Contact No.",
                "Address",
                "Aadhar No.",
                "Password",
                "Designation"
            )
        )

        for col in self.tree["columns"]:
            self.tree.heading(col, text=col, anchor=W)
            self.tree.column(col, stretch=True, minwidth=100)

        self.tree.column("Employee ID", width=100)
        self.tree.column("Employee Name", width=260)
        self.tree.column("Contact No.", width=140)
        self.tree.column("Address", width=250)

        self.DisplayData()

    def DisplayData(self):
        self.tree.delete(*self.tree.get_children())
        cur.execute("SELECT * FROM employee")
        fetch = cur.fetchall()
        for data in fetch:
            self.tree.insert("", "end", values=(data))

    def search_emp(self):
        val = []
        for i in self.tree.get_children():
            val.append(i)
            for j in self.tree.item(i)["values"]:
                val.append(j)

        to_search = self.entry1.get()
        for search in val:
            if search==to_search:
                self.tree.selection_set(val[val.index(search)-1])
                self.tree.focus(val[val.index(search)-1])
                messagebox.showinfo("Success!!", "Employee ID: {} found.".format(self.entry1.get()), parent=emp)
                break
        else: 
            messagebox.showerror("Oops!!", "Employee ID: {} not found.".format(self.entry1.get()), parent=emp)
    
    sel = []
    def on_tree_select(self, Event):
        self.sel.clear()
        for i in self.tree.selection():
            if i not in self.sel:
                self.sel.append(i)
        
        if len(self.sel) == 1:
            self.button4.configure(state=NORMAL)
            self.button5.configure(state=NORMAL)
        elif len(self.sel) > 1:
            self.button4.configure(state=DISABLED)
            self.button5.configure(state=NORMAL)
        else:
            self.button4.configure(state=DISABLED)
            self.button5.configure(state=DISABLED)

    def delete_emp(self):
        val = []
        to_delete = []

        if len(self.sel)!=0:
            sure = messagebox.askyesno("Confirm", "Are you sure you want to delete selected employee(s)?", parent=emp)
            if sure == True:
                for i in self.sel:
                    for j in self.tree.item(i)["values"]:
                        val.append(j)
                
                for j in range(len(val)):
                    if j%7==0:
                        to_delete.append(val[j])
                
                flag = 1

                for k in to_delete:
                    if k=="EMP0000":
                        flag = 0
                        break
                    else:
                        delete = "DELETE FROM employee WHERE emp_id = ?"
                        cur.execute(delete, [k])
                        db.commit()

                if flag==1:
                    messagebox.showinfo("Success!!", "Employee(s) deleted from database.", parent=emp)
                    self.sel.clear()
                    self.tree.delete(*self.tree.get_children())
                    self.DisplayData()
                else:
                    messagebox.showerror("Error!!","Cannot delete master admin.")
        else:
            messagebox.showerror("Error!!","Please select an employee.", parent=emp)

    def update_emp(self):
        if len(self.sel)==1:
            global vall
            vall = []
            for i in self.sel:
                for j in self.tree.item(i)["values"]:
                    vall.append(j)

            for widget in root.winfo_children():
                widget.destroy()
            global e_update
            e_update = root
            page8 = Update_Employee(e_update)
            page8.time()
            
            page8.entry_id.config(state="normal")
            page8.entry_id.insert(0, vall[0])
            page8.entry1.insert(0, vall[1])
            page8.entry2.insert(0, vall[2])
            page8.entry3.insert(0, vall[4])
            page8.entry4.set(vall[6])
            page8.entry5.insert(0, vall[3])
            page8.entry6.insert(0, vall[5])
        elif len(self.sel)==0:
            messagebox.showerror("Error","Please select an employee to update.")
        else:
            messagebox.showerror("Error","Can only update one employee at a time.")

        


    def add_emp(self):
        for widget in root.winfo_children():
            widget.destroy()
        global e_add
        e_add = root
        page6 = add_employee(e_add)
        page6.time()


    def ex(self):
        e_add.destroy()
        self.tree.delete(*self.tree.get_children())
        self.DisplayData()   

    def ex2(self):
        e_update.destroy()
        self.tree.delete(*self.tree.get_children())
        self.DisplayData()  



    def time(self):
        string = strftime("%H:%M:%S %p")
        self.clock.config(text=string)
        self.clock.after(1000, self.time)

    def Exit(self):
        sure = messagebox.askyesno("Exit","Are you sure you want to return to Admin panel?", parent=emp)
        if sure == True:
            for widget in root.winfo_children():
                widget.destroy()
            global page2
            page2 = Admin_Page(root)


    def Logout(self):
        sure = messagebox.askyesno("Logout", "Are you sure you want to logout?", parent=emp)
        if sure == True:
            emp.destroy()
            adm.destroy()
            root.deiconify()
            
            page1.entry1.delete(0, END)
            page1.entry2.delete(0, END)


class add_employee:
    def __init__(self, top=None):
        top.geometry("1920x1080")
        top.state('zoomed')
        top.minsize(640, 520)
        top.resizable(True, True)
        top.title("Add employee · Real Mart")
        e_add.configure(bg=T.BG_ROOT)
        T.setup_ttk(e_add)

        hdr = Frame(e_add, bg=T.PRIMARY_DIM, height=64)
        hdr.pack(fill=X)
        hdr.pack_propagate(False)
        hc = Frame(hdr, bg=T.PRIMARY_DIM)
        hc.pack(fill=BOTH, expand=True, padx=24, pady=12)
        Label(hc, text="New Team Member Entry", font=T.FONT_SECTION, bg=T.PRIMARY_DIM, fg=T.WHITE).pack(side=LEFT)
        self.clock = Label(hc, text="", font=T.FONT_UI, bg=T.PRIMARY_DIM, fg=T.WHITE)
        self.clock.pack(side=RIGHT)

        wrap = Frame(e_add, bg=T.BG_ROOT)
        wrap.pack(fill=BOTH, expand=True, padx=40, pady=32)

        card = Frame(
            wrap,
            bg=T.CARD,
            highlightthickness=2,
            highlightbackground=T.PRIMARY_DIM,
            padx=32,
            pady=32,
        )
        card.pack(fill=BOTH, expand=True)

        self.r1 = e_add.register(self.testint)
        self.r2 = e_add.register(self.testchar)

        def full_row(lbl, **kw):
            r = Frame(card, bg=T.CARD)
            r.pack(fill=X, pady=6)
            Label(r, text=lbl, font=T.FONT_UI_SM, bg=T.CARD, fg=T.TEXT_SUB, anchor=W).pack(fill=X)
            e = Entry(r, **kw)
            e.pack(fill=X, pady=(4, 0), ipady=6)
            T.entry_light(e)
            return e

        self.entry_id = full_row("Employee ID")
        self.entry_id.insert(0, random_emp_id(7))
        self.entry1 = full_row("Full name")
        self.entry2 = full_row("Contact (10 digits)", validate="key", validatecommand=(self.r1, "%P"))
        self.entry3 = full_row("Aadhaar (12 digits)", validate="key", validatecommand=(self.r1, "%P"))
        
        r4 = Frame(card, bg=T.CARD)
        r4.pack(fill=X, pady=6)
        Label(r4, text="Designation", font=T.FONT_UI_SM, bg=T.CARD, fg=T.TEXT_SUB, anchor=W).pack(fill=X)
        self.entry4 = ttk.Combobox(r4, values=["Admin", "Employee"], state="readonly")
        self.entry4.pack(fill=X, pady=(4, 0), ipady=6)
        self.entry4.set("Employee")
        
        self.entry5 = full_row("Address")
        Label(card, text="Password", font=T.FONT_UI_SM, bg=T.CARD, fg=T.TEXT_SUB, anchor=W).pack(
            fill=X, pady=(6, 0)
        )
        self.entry6 = Entry(card, show="*")
        self.entry6.pack(fill=X, pady=(4, 0), ipady=6)
        T.entry_light(self.entry6)

        btns = Frame(card, bg=T.CARD)
        btns.pack(fill=X, pady=(22, 0))
        self.button1 = Button(btns, text="Add employee", command=self.add)
        self.button1.pack(side=LEFT, padx=(0, 12))
        T.btn_primary(self.button1)
        self.button2 = Button(btns, text="Clear form", command=self.clearr)
        self.button2.pack(side=LEFT, padx=(0, 12))
        T.btn_secondary(self.button2)

        self.btn_back = Button(btns, text="Back", command=self.Exit)
        self.btn_back.pack(side=LEFT)
        T.btn_ghost(self.btn_back)

    def Exit(self):
        for widget in root.winfo_children():
            widget.destroy()
        global page5
        page5 = Employee(root)



    def testint(self, val):
        if val.isdigit():
            return True
        elif val == "":
            return True
        return False

    def testchar(self, val):
        if val.isalpha():
            return True
        elif val == "":
            return True
        return False

    def time(self):
        string = strftime("%H:%M:%S %p")
        self.clock.config(text=string)
        self.clock.after(1000, self.time)

    
    def add(self):
        emp_id = self.entry_id.get().strip()
        ename = self.entry1.get()
        econtact = self.entry2.get()
        eaddhar = self.entry3.get()
        edes = self.entry4.get()
        eadd = self.entry5.get()
        epass = self.entry6.get()

        if ename.strip():
            if valid_phone(econtact):
                if valid_aadhar(eaddhar):
                    if edes:
                        if eadd:
                            if epass:
                                if not emp_id: emp_id = random_emp_id(7)
                                insert = (
                                            "INSERT INTO employee(emp_id, name, contact_num, address, aadhar_num, password, designation) VALUES(?,?,?,?,?,?,?)"
                                        )
                                cur.execute(insert, [emp_id, ename.strip(), econtact.strip(), eadd.strip(), eaddhar.strip(), epass, edes.strip()])
                                db.commit()
                                messagebox.showinfo("Success!!", "Employee ID: {} successfully added in database.".format(emp_id), parent=e_add)
                                self.clearr()
                            else:
                                messagebox.showerror("Oops!", "Please enter a password.", parent=e_add)
                        else:
                            messagebox.showerror("Oops!", "Please enter address.", parent=e_add)
                    else:
                        messagebox.showerror("Oops!", "Please enter designation.", parent=e_add)
                else:
                    messagebox.showerror("Oops!", "Invalid Aadhar number.", parent=e_add)
            else:
                messagebox.showerror("Oops!", "Invalid phone number.", parent=e_add)
        else:
            messagebox.showerror("Oops!", "Please enter employee name.", parent=e_add)

    def clearr(self):
        # self.entry_id.delete(0, END) # ID is pre-filled/auto, maybe don't clear? Or clear and re-fill
        self.entry1.delete(0, END)
        self.entry2.delete(0, END)
        self.entry3.delete(0, END)
        self.entry5.delete(0, END)
        self.entry6.delete(0, END)


class Update_Employee:
    def __init__(self, top=None):
        top.geometry("1920x1080")
        top.state('zoomed')
        top.minsize(640, 520)
        top.resizable(True, True)
        top.title("Update employee · Real Mart")
        e_update.configure(bg=T.BG_ROOT)
        T.setup_ttk(e_update)

        hdr = Frame(e_update, bg=T.PRIMARY_DIM, height=64)
        hdr.pack(fill=X)
        hdr.pack_propagate(False)
        hc = Frame(hdr, bg=T.PRIMARY_DIM)
        hc.pack(fill=BOTH, expand=True, padx=24, pady=12)
        Label(hc, text="Adjust Team Profile", font=T.FONT_SECTION, bg=T.PRIMARY_DIM, fg=T.WHITE).pack(side=LEFT)
        self.clock = Label(hc, text="", font=T.FONT_UI, bg=T.PRIMARY_DIM, fg=T.WHITE)
        self.clock.pack(side=RIGHT)

        wrap = Frame(e_update, bg=T.BG_ROOT)
        wrap.pack(fill=BOTH, expand=True, padx=40, pady=32)

        card = Frame(
            wrap,
            bg=T.CARD,
            highlightthickness=2,
            highlightbackground=T.PRIMARY_DIM,
            padx=32,
            pady=32,
        )
        card.pack(fill=BOTH, expand=True)

        self.r1 = e_update.register(self.testint)
        self.r2 = e_update.register(self.testchar)

        def full_row(lbl, **kw):
            r = Frame(card, bg=T.CARD)
            r.pack(fill=X, pady=6)
            Label(r, text=lbl, font=T.FONT_UI_SM, bg=T.CARD, fg=T.TEXT_SUB, anchor=W).pack(fill=X)
            e = Entry(r, **kw)
            e.pack(fill=X, pady=(4, 0), ipady=6)
            T.entry_light(e)
            return e

        self.entry_id = full_row("Employee ID")
        self.entry1 = full_row("Full name")
        self.entry2 = full_row("Contact (10 digits)", validate="key", validatecommand=(self.r1, "%P"))
        self.entry3 = full_row("Aadhaar (12 digits)", validate="key", validatecommand=(self.r1, "%P"))
        
        r4 = Frame(card, bg=T.CARD)
        r4.pack(fill=X, pady=6)
        Label(r4, text="Designation", font=T.FONT_UI_SM, bg=T.CARD, fg=T.TEXT_SUB, anchor=W).pack(fill=X)
        self.entry4 = ttk.Combobox(r4, values=["Admin", "Employee"], state="readonly")
        self.entry4.pack(fill=X, pady=(4, 0), ipady=6)
        self.entry4.set("Employee")
        
        self.entry5 = full_row("Address")
        Label(card, text="Password", font=T.FONT_UI_SM, bg=T.CARD, fg=T.TEXT_SUB, anchor=W).pack(
            fill=X, pady=(6, 0)
        )
        self.entry6 = Entry(card, show="*")
        self.entry6.pack(fill=X, pady=(4, 0), ipady=6)
        T.entry_light(self.entry6)

        btns = Frame(card, bg=T.CARD)
        btns.pack(fill=X, pady=(22, 0))
        self.button1 = Button(btns, text="Save changes", command=self.update)
        self.button1.pack(side=LEFT, padx=(0, 12))
        T.btn_primary(self.button1)
        self.button2 = Button(btns, text="Clear form", command=self.clearr)
        self.button2.pack(side=LEFT, padx=(0, 12))
        T.btn_secondary(self.button2)

        self.btn_back = Button(btns, text="Back", command=self.Exit)
        self.btn_back.pack(side=LEFT)
        T.btn_ghost(self.btn_back)

    def Exit(self):
        for widget in root.winfo_children():
            widget.destroy()
        global page5
        page5 = Employee(root)

    def update(self):
        emp_id = self.entry_id.get().strip()
        ename = self.entry1.get()
        econtact = self.entry2.get()
        eaddhar = self.entry3.get()
        edes = self.entry4.get()
        eadd = self.entry5.get()
        epass = self.entry6.get()

        if ename.strip():
            if valid_phone(econtact):
                if valid_aadhar(eaddhar):
                    if edes:
                        if eadd:
                            if epass:
                                # Security: Check if target is an Admin (Case-Insensitive)
                                is_target_admin = (str(vall[6]).strip().lower() == "admin")
                                if is_target_admin:
                                    if not logged_in_id:
                                        messagebox.showerror("Session Error", "Could not verify your session. Please log out and log in again.", parent=e_update)
                                        return
                                        
                                    auth_pw = simpledialog.askstring("Security Authorization", "Enter YOUR current password to verify this Admin change:", show="*", parent=e_update)
                                    if auth_pw is None: return # User cancelled
                                    
                                    # Verify current user's password (strip just in case)
                                    cur.execute("SELECT password FROM employee WHERE emp_id = ?", [logged_in_id])
                                    stored_auth = cur.fetchone()
                                    if not stored_auth or auth_pw.strip() != str(stored_auth[0]).strip():
                                        messagebox.showerror("Access Denied", "Verification failed. Incorrect password.", parent=e_update)
                                        return

                                try:
                                    update = (
                                                "UPDATE employee SET emp_id = ?, name = ?, contact_num = ?, address = ?, aadhar_num = ?, password = ?, designation = ? WHERE emp_id = ?"
                                            )
                                    cur.execute(update, [emp_id, ename, econtact, eadd, eaddhar, epass, edes, vall[0]])
                                    db.commit()
                                except sqlite3.IntegrityError:
                                    messagebox.showerror("Database Error", "The Employee ID '{}' is already in use by another person. Please choose a different ID.".format(emp_id), parent=e_update)
                                    return
                                
                                # Auto-Logout if current user changed their own ID or Password
                                if str(vall[0]).strip() == str(logged_in_id).strip():
                                    if emp_id != vall[0] or epass != vall[5]:
                                        messagebox.showinfo("Security Update", "Your login credentials have changed. For security, please log in again.", parent=e_update)
                                        force_logout()
                                        return

                                messagebox.showinfo("Success!!", "Employee ID: {} successfully updated in database.".format(emp_id), parent=e_update)
                                vall.clear()
                                Employee.sel.clear()
                                self.Exit()
                            else:
                                messagebox.showerror("Oops!", "Please enter a password.", parent=e_update)
                        else:
                            messagebox.showerror("Oops!", "Please enter address.", parent=e_update)
                    else:
                        messagebox.showerror("Oops!", "Please enter designation.", parent=e_update)
                else:
                    messagebox.showerror("Oops!", "Invalid Aadhar number.", parent=e_update)
            else:
                messagebox.showerror("Oops!", "Invalid phone number.", parent=e_update)
        else:
            messagebox.showerror("Oops!", "Please enter employee name.", parent=e_update)


    def clearr(self):
        self.entry1.delete(0, END)
        self.entry2.delete(0, END)
        self.entry3.delete(0, END)
        self.entry4.delete(0, END)
        self.entry5.delete(0, END)
        self.entry6.delete(0, END)



    def testint(self, val):
        if val.isdigit():
            return True
        elif val == "":
            return True
        return False

    def testchar(self, val):
        if val.isalpha():
            return True
        elif val == "":
            return True
        return False

    def time(self):
        string = strftime("%H:%M:%S %p")
        self.clock.config(text=string)
        self.clock.after(1000, self.time)


        

class Payment_Config_Page:
    def __init__(self, top=None):
        top.geometry("1920x1080")
        top.state('zoomed')
        top.minsize(1080, 720)
        top.title("Payment Configuration · Real Mart")
        top.configure(bg=T.BG_ROOT)

        self.top = top
        self.upi_var = StringVar()
        self.payee_var = StringVar()
        self.active_filename = None
        self.qr_photo = None

        hdr = Frame(top, bg=T.PRIMARY_DIM, height=64)
        hdr.pack(fill=X)
        hdr.pack_propagate(False)
        hc = Frame(hdr, bg=T.PRIMARY_DIM)
        hc.pack(fill=BOTH, expand=True, padx=32, pady=16)
        Label(hc, text="FINANCIAL GATEWAY CONFIG", font=T.FONT_SECTION, bg=T.PRIMARY_DIM, fg=T.WHITE).pack(side=LEFT)
        self.clock = Label(hc, text="", font=T.FONT_UI, bg=T.PRIMARY_DIM, fg=T.WHITE)
        self.clock.pack(side=RIGHT)

        body = Frame(top, bg=T.BG_ROOT)
        body.pack(fill=BOTH, expand=True, padx=48, pady=40)

        # Use a PanedWindow to ensure both sides are visible and adjustable
        panes = ttk.PanedWindow(body, orient=HORIZONTAL)
        panes.pack(fill=BOTH, expand=True)

        # Left side: Form
        self.left_pane = Frame(panes, bg=T.CARD, padx=20, pady=20)
        panes.add(self.left_pane, weight=1)

        Label(self.left_pane, text="Add New QR Code", font=T.FONT_TITLE, bg=T.CARD, fg=T.TEXT_ON_LIGHT).pack(anchor=W)
        Label(self.left_pane, text="Link a UPI ID with a QR image.", font=T.FONT_UI_SM, bg=T.CARD, fg=T.TEXT_SUB).pack(anchor=W, pady=(4, 20))

        Label(self.left_pane, text="UPI ID / Phone Number", font=T.FONT_SECTION, bg=T.CARD, fg=T.TEXT_ON_LIGHT).pack(anchor=W)
        self.entry_upi = Entry(self.left_pane, textvariable=self.upi_var, font=T.FONT_UI)
        self.entry_upi.pack(fill=X, pady=(6, 16), ipady=8)
        T.entry_light(self.entry_upi)

        Label(self.left_pane, text="Display Name (shown in GPay/PhonePe)", font=T.FONT_SECTION, bg=T.CARD, fg=T.TEXT_ON_LIGHT).pack(anchor=W)
        self.entry_payee = Entry(self.left_pane, textvariable=self.payee_var, font=T.FONT_UI)
        self.entry_payee.pack(fill=X, pady=(6, 16), ipady=8)
        T.entry_light(self.entry_payee)
        self.payee_var.set("Real Mart")

        Label(self.left_pane, text="QR Image File", font=T.FONT_SECTION, bg=T.CARD, fg=T.TEXT_ON_LIGHT).pack(anchor=W)
        self.btn_choose = Button(self.left_pane, text="Choose File...", command=self.choose_file)
        self.btn_choose.pack(fill=X, pady=(6, 20))
        T.btn_secondary(self.btn_choose)

        self.btn_add = Button(self.left_pane, text="Add to POS System", command=self.add_qr)
        self.btn_add.pack(fill=X, pady=(10, 0), ipady=10)
        T.btn_primary(self.btn_add)

        # Modern Security Section
        self.sec_frame = Frame(self.left_pane, bg=T.CARD_SOFT, highlightthickness=1, highlightbackground=T.BORDER_SUBTLE, padx=16, pady=16)
        self.sec_frame.pack(fill=X, pady=(32, 20))

        Label(self.sec_frame, text="🛡️ Security Authorization", font=T.FONT_SECTION, bg=T.CARD_SOFT, fg=T.PRIMARY).pack(anchor=W)
        Label(self.sec_frame, text="Update administrative PIN.", font=T.FONT_UI_SM, bg=T.CARD_SOFT, fg=T.TEXT_SUB).pack(anchor=W, pady=(2, 12))

        # Current PIN with Toggle
        Label(self.sec_frame, text="Current PIN", font=T.FONT_UI_SM, bg=T.CARD_SOFT, fg=T.TEXT_ON_LIGHT).pack(anchor=W)
        cp_row = Frame(self.sec_frame, bg=T.CARD_SOFT)
        cp_row.pack(fill=X, pady=(4, 12))
        self.entry_old_pin = Entry(cp_row, show="*", font=T.FONT_UI)
        self.entry_old_pin.pack(side=LEFT, fill=X, expand=True, ipady=6)
        T.entry_light(self.entry_old_pin)
        self.btn_show1 = Button(cp_row, text="👁️", font=("Segoe UI Symbol", 10), command=lambda: self.toggle_pin(self.entry_old_pin, self.btn_show1), width=3)
        self.btn_show1.pack(side=LEFT, padx=(6, 0))
        T.btn_secondary(self.btn_show1)
        self.btn_show1.configure(padx=0, pady=4)

        # New PIN with Toggle
        Label(self.sec_frame, text="New PIN", font=T.FONT_UI_SM, bg=T.CARD_SOFT, fg=T.TEXT_ON_LIGHT).pack(anchor=W)
        np_row = Frame(self.sec_frame, bg=T.CARD_SOFT)
        np_row.pack(fill=X, pady=(4, 16))
        self.entry_new_pin = Entry(np_row, show="*", font=T.FONT_UI)
        self.entry_new_pin.pack(side=LEFT, fill=X, expand=True, ipady=6)
        T.entry_light(self.entry_new_pin)
        self.btn_show2 = Button(np_row, text="👁️", font=("Segoe UI Symbol", 10), command=lambda: self.toggle_pin(self.entry_new_pin, self.btn_show2), width=3)
        self.btn_show2.pack(side=LEFT, padx=(6, 0))
        T.btn_secondary(self.btn_show2)
        self.btn_show2.configure(padx=0, pady=4)

        self.btn_update_pin = Button(self.sec_frame, text="Update PIN", command=self.change_pin)
        self.btn_update_pin.pack(fill=X, ipady=8)
        T.btn_primary(self.btn_update_pin)
        
        self.status_lbl = Label(self.sec_frame, text="", font=T.FONT_SMALL, bg=T.CARD_SOFT, fg=T.PRIMARY)
        self.status_lbl.pack(pady=(8, 0))

        # Bind Enter keys
        self.entry_old_pin.bind("<Return>", lambda e: self.change_pin())
        self.entry_new_pin.bind("<Return>", lambda e: self.change_pin())

        self.btn_back = Button(self.left_pane, text="← Back to hub", command=self.Exit)
        self.btn_back.pack(side=BOTTOM, fill=X, pady=(16, 0))
        T.btn_secondary(self.btn_back)

        # Right side: Treeview List
        self.right_pane = Frame(panes, bg=T.BG_ROOT, padx=20, pady=20)
        panes.add(self.right_pane, weight=2)

        Label(self.right_pane, text="Active Payment Options", font=T.FONT_SECTION, bg=T.BG_ROOT, fg=T.TEXT_ON_LIGHT).pack(anchor=W, pady=(0, 10))
        
        # Treeview is much more reliable for lists
        cols = ("id", "upi", "payee", "file")
        self.tree = ttk.Treeview(self.right_pane, columns=cols, show="headings", height=10)
        self.tree.heading("id", text="ID")
        self.tree.heading("upi", text="UPI ID")
        self.tree.heading("payee", text="Display Name")
        self.tree.heading("file", text="Image Filename")
        
        self.tree.column("id", width=40, anchor=CENTER)
        self.tree.column("upi", width=160, anchor=W)
        self.tree.column("payee", width=160, anchor=W)
        self.tree.column("file", width=200, anchor=W)
        
        self.tree.pack(fill=X, pady=(0, 20))
        
        # Delete button for selected
        self.btn_delete = Button(self.right_pane, text="Delete Selected QR", command=self.delete_selected)
        self.btn_delete.pack(anchor=W)
        T.btn_secondary(self.btn_delete)
        self.btn_delete.configure(fg="#D32F2F")

        # Preview area for selected
        self.preview_frame = Frame(self.right_pane, bg=T.CARD, highlightthickness=1, highlightbackground=T.BORDER_SUBTLE)
        self.preview_frame.pack(fill=BOTH, expand=True, pady=(20, 0))
        self.preview_label = Label(self.preview_frame, text="Select an option to see preview", bg=T.CARD, fg=T.TEXT_SUB)
        self.preview_label.pack(expand=True, fill=BOTH)

        self.tree.bind("<<TreeviewSelect>>", self.on_tree_select)
        
        self.refresh_list()
        self.time()

    def choose_file(self):
        from tkinter import filedialog
        path = filedialog.askopenfilename(title="Select QR Image", filetypes=[("Image Files", "*.png *.jpg *.jpeg *.bmp")])
        if path:
            self.active_filename = path
            self.btn_choose.configure(text=f"Selected: {os.path.basename(path)}")

    def add_qr(self):
        if not self.active_filename:
            messagebox.showwarning("Warning", "Please select an image file first.", parent=self.top)
            return
            
        upi = self.upi_var.get().strip()
        try:
            base = os.path.dirname(os.path.abspath(__file__))
            qrs_dir = os.path.join(base, "images", "qrs")
            os.makedirs(qrs_dir, exist_ok=True)
            
            fname = os.path.basename(self.active_filename)
            # Add timestamp to filename for uniqueness
            unique_name = f"{int(time.time())}_{fname}"
            dest = os.path.join(qrs_dir, unique_name)
            
            shutil.copy(self.active_filename, dest)
            
            payee = self.payee_var.get().strip() or "Real Mart"
            cur.execute("INSERT INTO payment_config (filename, upi_id, payee_name) VALUES (?, ?, ?)", (unique_name, upi, payee))
            db.commit()
            
            messagebox.showinfo("Success", "Card added successfully!", parent=self.top)
            self.upi_var.set("")
            self.active_filename = None
            self.btn_choose.configure(text="Choose File...")
            self.refresh_list()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save: {e}", parent=self.top)

    def change_pin(self):
        old_pin = self.entry_old_pin.get().strip()
        new_pin = self.entry_new_pin.get().strip()

        if not old_pin or not new_pin:
            self.status_lbl.configure(text="Please fill both PIN fields.", fg="#D32F2F")
            return

        if not new_pin.isdigit() or len(new_pin) < 4:
            self.status_lbl.configure(text="New PIN must be at least 4 digits.", fg="#D32F2F")
            return

        self.status_lbl.configure(text="Verifying...", fg=T.PRIMARY)
        self.top.update_idletasks()

        # Fetch actual PIN from database
        cur.execute("SELECT value FROM settings WHERE key='payment_pin'")
        res = cur.fetchone()
        db_pin = res[0] if res else "1234"

        if old_pin != db_pin:
            self.status_lbl.configure(text="Current PIN is incorrect.", fg="#D32F2F")
            return

        try:
            cur.execute("UPDATE settings SET value = ? WHERE key = 'payment_pin'", (new_pin,))
            db.commit()
            self.status_lbl.configure(text="🛡️ PIN updated successfully!", fg=T.PRIMARY)
            messagebox.showinfo("Success", "Security PIN updated successfully!", parent=self.top)
            self.entry_old_pin.delete(0, END)
            self.entry_new_pin.delete(0, END)
        except Exception as e:
            self.status_lbl.configure(text="Update failed.", fg="#D32F2F")
            messagebox.showerror("Error", f"Failed to update PIN: {e}", parent=self.top)

    def toggle_pin(self, entry, btn):
        if entry.cget("show") == "*":
            entry.configure(show="")
            btn.configure(text="🔒")
        else:
            entry.configure(show="*")
            btn.configure(text="👁️")

    def refresh_list(self):
        for i in self.tree.get_children():
            self.tree.delete(i)
        self.preview_label.configure(image="", text="Select an option to see preview")
            
        try:
            cur.execute("SELECT qr_id, upi_id, payee_name, filename FROM payment_config ORDER BY qr_id DESC")
            rows = cur.fetchall()
            for row in rows:
                self.tree.insert("", END, values=row)
        except Exception as e:
            print(f"Refresh error: {e}")

    def on_tree_select(self, event):
        sel = self.tree.selection()
        if not sel: return
        
        item = self.tree.item(sel[0])
        qid, upi, payee, fname = item['values']
        
        base = os.path.dirname(os.path.abspath(__file__))
        path = os.path.join(base, "images", "qrs", fname)
        if os.path.exists(path):
            try:
                from PIL import Image, ImageTk
                img = Image.open(path).convert("RGB")
                img.thumbnail((300, 300), Image.Resampling.LANCZOS)
                self.qr_photo = ImageTk.PhotoImage(img)
                self.preview_label.configure(image=self.qr_photo, text="")
                self.preview_label.image = self.qr_photo
            except Exception:
                self.preview_label.configure(image="", text=f"File: {fname}\n(Preview unavailable)")
        else:
            self.preview_label.configure(image="", text="Image file missing from server")

    def delete_selected(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Warning", "Please select a payment option to delete.", parent=self.top)
            return
            
        item = self.tree.item(sel[0])
        qid, upi, payee, fname = item['values']
        
        if not messagebox.askyesno("Confirm", f"Delete payment option '{upi}'?", parent=self.top):
            return
            
        try:
            cur.execute("DELETE FROM payment_config WHERE qr_id = ?", (qid,))
            db.commit()
            
            base = os.path.dirname(os.path.abspath(__file__))
            path = os.path.join(base, "images", "qrs", fname)
            if os.path.exists(path): os.remove(path)
            
            self.refresh_list()
            messagebox.showinfo("Success", "Deleted successfully.", parent=self.top)
        except Exception as e:
            messagebox.showerror("Error", f"Delete failed: {e}", parent=self.top)

    def delete_card(self, qid, fname):
        if not messagebox.askyesno("Confirm Delete", f"Delete this payment option?", parent=self.top):
            return
        import os
        try:
            base = os.path.dirname(os.path.abspath(__file__))
            path = os.path.join(base, "images", "qrs", fname)
            if os.path.exists(path): os.remove(path)
            
            cur.execute("DELETE FROM payment_config WHERE qr_id = ?", (qid,))
            db.commit()
            self.refresh_list()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to delete: {e}", parent=self.top)

    def time(self):
        string = strftime("%H:%M:%S %p")
        self.clock.config(text=string)
        self.clock.after(1000, self.time)

    def Exit(self):
        for widget in root.winfo_children():
            widget.destroy()
        global page2
        page2 = Admin_Page(root)


class Invoice:
    def __init__(self, top=None):
        top.geometry("1920x1080")
        top.state('zoomed')
        top.minsize(1100, 720)
        top.resizable(True, True)
        top.title("Invoices & History · Real Mart")
        invoice.configure(bg=T.BG_ROOT)

        # Asset
        fin_img = T.load_image("fin_deco.png", size=(320, 600))
        img_refs['fin_deco'] = fin_img

        hdr = Frame(invoice, bg=T.PRIMARY_DIM, height=64)
        hdr.pack(fill=X)
        hdr.pack_propagate(False)
        hr = Frame(hdr, bg=T.PRIMARY_DIM)
        hr.pack(fill=BOTH, expand=True, padx=24, pady=12)
        self.message = Label(
            hr,
            text="BILLING HISTORY",
            font=T.FONT_SECTION,
            bg=T.PRIMARY_DIM,
            fg=T.WHITE,
        )
        self.message.pack(side=LEFT)
        self.clock = Label(hr, text="", font=T.FONT_UI, bg=T.PRIMARY_DIM, fg=T.WHITE)
        self.clock.pack(side=RIGHT)

        body = Frame(invoice, bg=T.BG_ROOT)
        body.pack(fill=BOTH, expand=True, padx=24, pady=24)

        sidebar = Frame(body, bg=T.BG_PANEL, padx=24, pady=24)
        sidebar.pack(side=LEFT, fill=Y, padx=(0, 24))
        sidebar.configure(width=340)
        sidebar.pack_propagate(False)

        if fin_img:
            Label(sidebar, image=fin_img, bg=T.BG_PANEL).pack(pady=(0, 24))

        Label(
            sidebar,
            text="Ledger Actions",
            font=T.FONT_SECTION,
            bg=T.BG_PANEL,
            fg=T.TEXT_ON_LIGHT,
        ).pack(anchor=W, pady=(0, 16))
        self.button3 = Button(sidebar, text="Delete Selected Bill", command=self.delete_invoice)
        self.button3.pack(fill=X, pady=6, ipady=4)
        T.btn_primary(self.button3)
        self.button3.configure(state=DISABLED)

        Label(
            sidebar,
            text="Audit Search",
            font=T.FONT_SECTION,
            bg=T.BG_PANEL,
            fg=T.TEXT_ON_LIGHT,
        ).pack(anchor=W, pady=(24, 12))
        sf = Frame(sidebar, bg=T.BG_PANEL)
        sf.pack(fill=X)
        self.entry1 = Entry(sf)
        self.entry1.pack(side=LEFT, fill=X, expand=True, ipady=10)
        T.entry_light(self.entry1)
        self.button1 = Button(sf, text="Go", command=self.search_inv)
        self.button1.pack(side=LEFT, padx=(10, 0))
        T.btn_primary(self.button1)

        self.button4 = Button(sidebar, text="Dashboard HUB", command=self.Exit)
        self.button4.pack(side=BOTTOM, fill=X, pady=(20, 0), ipady=6)
        T.btn_secondary(self.button4)

        Label(
            sidebar,
            text="Tip: double-click a row to open full bill details.",
            font=T.FONT_UI_SM,
            bg=T.BG_PANEL,
            fg=T.TEXT_MUTED,
            wraplength=280,
            justify=LEFT,
        ).pack(side=BOTTOM, anchor=W, pady=(16, 0))

        main = Frame(body, bg=T.BG_ROOT)
        main.pack(side=LEFT, fill=BOTH, expand=True)

        Label(
            main,
            text="Comprehensive bill history",
            font=T.FONT_SECTION,
            bg=T.BG_ROOT,
            fg=T.TEXT_ON_LIGHT,
        ).pack(anchor=W, pady=(0, 12))

        tree_wrap = Frame(
            main,
            bg=T.CARD,
            highlightthickness=1,
            highlightbackground=T.BORDER_SUBTLE,
        )
        tree_wrap.pack(fill=BOTH, expand=True)
        tree_wrap.rowconfigure(0, weight=1)
        tree_wrap.columnconfigure(0, weight=1)

        self.scrollbarx = Scrollbar(tree_wrap, orient=HORIZONTAL, bg=T.CARD)
        self.scrollbary = Scrollbar(tree_wrap, orient=VERTICAL, bg=T.CARD)
        self.tree = ttk.Treeview(
            tree_wrap,
            style="RM.Treeview",
            yscrollcommand=self.scrollbary.set,
            xscrollcommand=self.scrollbarx.set,
            selectmode="extended",
        )
        self.tree.grid(row=0, column=0, sticky=NSEW)
        self.scrollbary.grid(row=0, column=1, sticky=NS)
        self.scrollbarx.grid(row=1, column=0, sticky=EW)

        self.tree.bind("<<TreeviewSelect>>", self.on_tree_select)
        self.tree.bind("<Double-1>", self.double_tap)
        self.scrollbary.configure(command=self.tree.yview)
        self.scrollbarx.configure(command=self.tree.xview)

        self.tree.configure(
            columns=(
                "Bill Number",
                "Date",
                "Customer Name",
                "Customer Phone No.",
                "Payment",
                "Bill time",
            )
        )

        for col in self.tree["columns"]:
            self.tree.heading(col, text=col, anchor=W)
            self.tree.column(col, stretch=True, minwidth=100)

        self.tree.column("Bill Number", width=140)
        self.tree.column("Date", width=120)
        self.tree.column("Customer Name", width=220)
        self.tree.column("Customer Phone No.", width=160)

        self.DisplayData()


    def DisplayData(self):
        self.tree.delete(*self.tree.get_children())
        cur.execute(
            "SELECT bill_no, date, customer_name, customer_no, "
            "COALESCE(payment_method, 'Cash'), COALESCE(bill_time, '') FROM bill"
        )
        fetch = cur.fetchall()
        for data in fetch:
            self.tree.insert("", "end", values=data)

    sel = []
    def on_tree_select(self, Event):
        self.sel.clear()
        for i in self.tree.selection():
            if i not in self.sel:
                self.sel.append(i)
        
        if len(self.sel) >= 1:
            self.button3.configure(state=NORMAL)
        else:
            self.button3.configure(state=DISABLED)

    def double_tap(self, Event):
        item = self.tree.identify("item", Event.x, Event.y)
        if not item:
            return
        vals = self.tree.item(item).get("values") or []
        if not vals:
            return
        global bill_num
        bill_num = vals[0]

        global bill
        bill = Toplevel()
        open_bill(bill)
        bill.mainloop()

        


    def delete_invoice(self):
        val = []
        to_delete = []

        if len(self.sel)!=0:
            sure = messagebox.askyesno("Confirm", "Are you sure you want to delete selected invoice(s)?", parent=invoice)
            if sure == True:
                for i in self.sel:
                    for j in self.tree.item(i)["values"]:
                        val.append(j)
                
                for j in range(len(val)):
                    if j % 6 == 0:
                        to_delete.append(val[j])
                
                for k in to_delete:
                    delete = "DELETE FROM bill WHERE bill_no = ?"
                    cur.execute(delete, [k])
                    db.commit()

                messagebox.showinfo("Success!!", "Invoice(s) deleted from database.", parent=invoice)
                self.sel.clear()
                self.tree.delete(*self.tree.get_children())

                self.DisplayData()
        else:
            messagebox.showerror("Error!!","Please select an invoice", parent=invoice)

    def search_inv(self):
        val = []
        for i in self.tree.get_children():
            val.append(i)
            for j in self.tree.item(i)["values"]:
                val.append(j)

        to_search = self.entry1.get()
        for search in val:
            if search==to_search:
                self.tree.selection_set(val[val.index(search)-1])
                self.tree.focus(val[val.index(search)-1])
                messagebox.showinfo("Success!!", "Bill Number: {} found.".format(self.entry1.get()), parent=invoice)
                break
        else: 
            messagebox.showerror("Oops!!", "Bill NUmber: {} not found.".format(self.entry1.get()), parent=invoice)


    def Logout(self):
        sure = messagebox.askyesno("Logout", "Are you sure you want to logout?", parent=invoice)
        if sure == True:
            invoice.destroy()
            adm.destroy()
            root.deiconify()
            page1.entry1.delete(0, END)
            page1.entry2.delete(0, END)

    def time(self):
        string = strftime("%H:%M:%S %p")
        self.clock.config(text=string)
        self.clock.after(1000, self.time)

    def Exit(self):
        sure = messagebox.askyesno("Exit","Are you sure you want to return to Admin panel?", parent=invoice)
        if sure == True:
            for widget in root.winfo_children():
                widget.destroy()
            global page2
            page2 = Admin_Page(root)


class open_bill:
    def __init__(self, top=None):
        top.geometry("1920x1080")
        top.state('zoomed')
        top.minsize(560, 400)
        top.resizable(True, True)
        top.title("Bill · Real Mart")
        bill.configure(bg=T.BG_ROOT)

        hdr = Frame(bill, bg=T.PRIMARY_DIM, height=64)
        hdr.pack(fill=X)
        hdr.pack_propagate(False)
        Label(hdr, text="Official Invoice Document", font=T.FONT_SECTION, bg=T.PRIMARY_DIM, fg=T.WHITE).pack(
            expand=True, fill=BOTH, padx=24, pady=16
        )

        body = Frame(bill, bg=T.BG_ROOT, padx=20, pady=16)
        body.pack(fill=BOTH, expand=True)

        meta = Frame(body, bg=T.CARD, highlightthickness=1, highlightbackground=T.BORDER_SUBTLE, padx=16, pady=14)
        meta.pack(fill=X, pady=(0, 12))

        g = Frame(meta, bg=T.CARD)
        g.pack(fill=X)
        Label(g, text="Customer", font=T.FONT_UI_SM, bg=T.CARD, fg=T.TEXT_SUB).grid(row=0, column=0, sticky=W)
        self.name_message = Text(g, height=1, width=28, font=T.FONT_UI, relief=FLAT, bg=T.CARD, fg=T.TEXT_ON_LIGHT)
        self.name_message.grid(row=1, column=0, sticky=W, padx=(0, 24))
        Label(g, text="Phone", font=T.FONT_UI_SM, bg=T.CARD, fg=T.TEXT_SUB).grid(row=0, column=1, sticky=W)
        self.num_message = Text(g, height=1, width=14, font=T.FONT_UI, relief=FLAT, bg=T.CARD, fg=T.TEXT_ON_LIGHT)
        self.num_message.grid(row=1, column=1, sticky=W)
        Label(g, text="Bill #", font=T.FONT_UI_SM, bg=T.CARD, fg=T.TEXT_SUB).grid(row=2, column=0, sticky=W, pady=(10, 0))
        self.bill_message = Text(g, height=1, width=28, font=T.FONT_UI, relief=FLAT, bg=T.CARD, fg=T.ORANGE)
        self.bill_message.grid(row=3, column=0, sticky=W, padx=(0, 24))
        Label(g, text="Date", font=T.FONT_UI_SM, bg=T.CARD, fg=T.TEXT_SUB).grid(row=2, column=1, sticky=W, pady=(10, 0))
        self.bill_date_message = Text(g, height=1, width=14, font=T.FONT_UI, relief=FLAT, bg=T.CARD, fg=T.TEXT_ON_LIGHT)
        self.bill_date_message.grid(row=3, column=1, sticky=W)
        Label(g, text="Payment", font=T.FONT_UI_SM, bg=T.CARD, fg=T.TEXT_SUB).grid(
            row=4, column=0, sticky=W, pady=(10, 0)
        )
        self.pay_message = Text(g, height=1, width=28, font=T.FONT_UI, relief=FLAT, bg=T.CARD, fg=T.TEXT_ON_LIGHT)
        self.pay_message.grid(row=5, column=0, sticky=W, padx=(0, 24))
        Label(g, text="Recorded at", font=T.FONT_UI_SM, bg=T.CARD, fg=T.TEXT_SUB).grid(
            row=4, column=1, sticky=W, pady=(10, 0)
        )
        self.time_message = Text(g, height=1, width=22, font=T.FONT_UI, relief=FLAT, bg=T.CARD, fg=T.ORANGE)
        self.time_message.grid(row=5, column=1, sticky=W)

        self.Scrolledtext1 = tkst.ScrolledText(
            body,
            height=16,
            borderwidth=0,
            font=T.FONT_MONO,
            bg=T.CARD,
            fg=T.TEXT_ON_LIGHT,
            relief=FLAT,
            highlightthickness=1,
            highlightbackground=T.BORDER_SUBTLE,
            highlightcolor=T.ORANGE,
        )
        self.Scrolledtext1.pack(fill=BOTH, expand=True)

        find_bill = "SELECT * FROM bill WHERE bill_no = ?"
        cur.execute(find_bill, [bill_num])
        results = cur.fetchall()
        if results:
            br = db_init.parse_bill_row(results[0])
            self.name_message.insert(END, br["customer_name"])
            self.name_message.configure(state="disabled")

            self.num_message.insert(END, br["customer_no"])
            self.num_message.configure(state="disabled")

            self.bill_message.insert(END, br["bill_no"])
            self.bill_message.configure(state="disabled")

            self.bill_date_message.insert(END, br["date"])
            self.bill_date_message.configure(state="disabled")

            self.pay_message.insert(END, br["payment_method"] or "Cash")
            self.pay_message.configure(state="disabled")
            bt = br["bill_time"] or ""
            short_bt = bt[11:19] if bt and len(bt) >= 19 else (bt or "—")
            self.time_message.insert(END, short_bt if short_bt else "—")
            self.time_message.configure(state="disabled")

            if (br["payment_method"] or "") == "Cash" and br["cash_tendered"] is not None:
                Label(g, text="Cash received", font=T.FONT_UI_SM, bg=T.CARD, fg=T.TEXT_SUB).grid(
                    row=6, column=0, sticky=W, pady=(10, 0)
                )
                cx = Text(g, height=1, width=22, font=T.FONT_UI, relief=FLAT, bg=T.CARD, fg=T.TEXT_ON_LIGHT)
                cx.grid(row=7, column=0, sticky=W, padx=(0, 24))
                cx.insert(END, "Rs. {:.2f}".format(float(br["cash_tendered"])))
                cx.configure(state="disabled")
                Label(g, text="Change returned", font=T.FONT_UI_SM, bg=T.CARD, fg=T.TEXT_SUB).grid(
                    row=6, column=1, sticky=W, pady=(10, 0)
                )
                cy = Text(g, height=1, width=18, font=T.FONT_UI, relief=FLAT, bg=T.CARD, fg=T.PRIMARY_DIM)
                cy.grid(row=7, column=1, sticky=W)
                chg = br["change_amount"]
                cy.insert(END, "Rs. {:.2f}".format(float(chg)) if chg is not None else "—")
                cy.configure(state="disabled")

            self.Scrolledtext1.configure(state="normal")
            self.Scrolledtext1.insert(END, br["bill_details"])
            self.Scrolledtext1.configure(state="disabled")

            b_row = Frame(body, bg=T.BG_ROOT)
            b_row.pack(fill=X, pady=(16, 0))
            b_close = Button(b_row, text="Close Document", command=bill.destroy)
            b_close.pack(side=RIGHT)
            T.btn_secondary(b_close)

class Sales_Dashboard_Page:
    def __init__(self, top=None):
        top.geometry("1920x1080")
        top.state('zoomed')
        top.minsize(1200, 800)
        top.title("Analytics · Real Mart Intelligence")
        top.configure(bg=T.BG_ROOT)

        hdr = Frame(top, bg=T.PRIMARY_DIM, height=72)
        hdr.pack(fill=X)
        hdr.pack_propagate(False)
        hc = Frame(hdr, bg=T.PRIMARY_DIM)
        hc.pack(fill=BOTH, expand=True, padx=32, pady=16)
        Label(hc, text="STRATEGIC SALES INTELLIGENCE", font=T.FONT_SECTION, bg=T.PRIMARY_DIM, fg=T.WHITE).pack(side=LEFT)
        self.clock = Label(hc, text="", font=T.FONT_UI, bg=T.PRIMARY_DIM, fg=T.WHITE)
        self.clock.pack(side=RIGHT)

        body = Frame(top, bg=T.BG_ROOT)
        body.pack(fill=BOTH, expand=True, padx=48, pady=40)

        # 1. Summary Cards
        summary_frame = Frame(body, bg=T.BG_ROOT)
        summary_frame.pack(fill=X, pady=(0, 40))
        
        cur.execute("SELECT COUNT(*), SUM(total_amount) FROM bill WHERE date = ?", (str(date.today()),))
        today_count, today_sum = cur.fetchone()
        today_sum = today_sum or 0.0
        avg = today_sum / today_count if today_count > 0 else 0.0

        def stat_card(parent, title, value, color):
            f = Frame(parent, bg=T.CARD, highlightthickness=1, highlightbackground=T.BORDER_SUBTLE, padx=24, pady=24)
            f.pack(side=LEFT, fill=X, expand=True, padx=12)
            Label(f, text=title, font=T.FONT_UI, bg=T.CARD, fg=T.TEXT_SUB).pack(anchor=W)
            Label(f, text=value, font=(T.FONT_FAMILY, 32, "bold"), bg=T.CARD, fg=color).pack(anchor=W, pady=(8, 0))
            return f

        stat_card(summary_frame, "Today's Revenue", f"Rs. {today_sum:,.2f}", T.PRIMARY)
        stat_card(summary_frame, "Bills Issued", str(today_count), T.PRIMARY_DIM)
        stat_card(summary_frame, "Avg. Ticket", f"Rs. {avg:,.2f}", T.PRIMARY_DIM)

        cur.execute("SELECT expiry_date FROM raw_inventory WHERE expiry_date != 'N/A'")
        all_exp = cur.fetchall()
        today_dt = date.today()
        expired_count = 0
        warning_count = 0
        for (exstr,) in all_exp:
            try:
                ex_dt = datetime.strptime(exstr, "%Y-%m-%d").date()
                days = (ex_dt - today_dt).days
                if days < 0: expired_count += 1
                elif days <= 7: warning_count += 1
            except: pass
        
        stat_card(summary_frame, "Expired", f"{expired_count}", "#D32F2F" if expired_count > 0 else T.TEXT_SUB)
        stat_card(summary_frame, "Expiring Soon", f"{warning_count}", "#FFA000" if warning_count > 0 else T.TEXT_SUB)

        # 2. Charts section
        charts_frame = Frame(body, bg=T.BG_ROOT)
        charts_frame.pack(fill=BOTH, expand=True)

        # LEFT: Weekly Trend
        trend_card = Frame(charts_frame, bg=T.CARD, highlightthickness=1, highlightbackground=T.BORDER_SUBTLE, padx=32, pady=32)
        trend_card.pack(side=LEFT, fill=BOTH, expand=True, padx=(0, 16))
        Label(trend_card, text="Weekly Revenue Trend", font=T.FONT_SECTION, bg=T.CARD, fg=T.TEXT_ON_LIGHT).pack(anchor=W)
        
        self.trend_canvas = Canvas(trend_card, bg=T.CARD, highlightthickness=0)
        self.trend_canvas.pack(fill=BOTH, expand=True, pady=(32, 0))
        self.trend_canvas.bind("<Configure>", lambda e: self.draw_trend())

        # RIGHT: Payment Modes
        pay_card = Frame(charts_frame, bg=T.CARD, highlightthickness=1, highlightbackground=T.BORDER_SUBTLE, padx=32, pady=32)
        pay_card.pack(side=LEFT, fill=BOTH, expand=True, padx=(16, 0))
        Label(pay_card, text="Payment Method Mix", font=T.FONT_SECTION, bg=T.CARD, fg=T.TEXT_ON_LIGHT).pack(anchor=W)
        
        self.pay_canvas = Canvas(pay_card, bg=T.CARD, highlightthickness=0)
        self.pay_canvas.pack(fill=BOTH, expand=True, pady=(32, 0))
        self.pay_canvas.bind("<Configure>", lambda e: self.draw_payments())

        self.btn_back = Button(body, text="← Return to Hub", command=self.Exit)
        self.btn_back.pack(side=BOTTOM, anchor=W, pady=(32, 0), ipady=6, padx=12)
        T.btn_secondary(self.btn_back)

    def time(self):
        string = strftime("%H:%M:%S %p")
        self.clock.config(text=string)
        self.clock.after(1000, self.time)

    def draw_trend(self):
        c = self.trend_canvas
        c.delete("all")
        w, h = c.winfo_width(), c.winfo_height()
        if w < 100: return
        
        padding = 40
        chart_w = w - (padding * 2)
        chart_h = h - (padding * 2)
        
        # Get last 7 days data
        from datetime import timedelta
        dates = [(date.today() - timedelta(days=i)) for i in range(6, -1, -1)]
        data = []
        for d in dates:
            cur.execute("SELECT SUM(total_amount) FROM bill WHERE date = ?", (str(d),))
            val = cur.fetchone()[0] or 0.0
            data.append(val)
        
        max_val = max(data) if max(data) > 0 else 100
        step_x = chart_w / 6
        
        points = []
        for i, val in enumerate(data):
            x = padding + (i * step_x)
            y = (h - padding) - (val / max_val * chart_h)
            points.append((x, y))
            # Draw date labels
            c.create_text(x, h - padding + 15, text=dates[i].strftime("%d/%m"), font=T.FONT_SMALL, fill=T.TEXT_SUB)

        # Draw axis
        c.create_line(padding, h - padding, padding + chart_w, h - padding, fill=T.BORDER_SUBTLE)
        
        if len(points) > 1:
            c.create_line(points, fill=T.PRIMARY, width=3, smooth=True)
            for x, y in points:
                c.create_oval(x-4, y-4, x+4, y+4, fill=T.PRIMARY_LIGHT, outline=T.PRIMARY)

    def draw_payments(self):
        c = self.pay_canvas
        c.delete("all")
        w, h = c.winfo_width(), c.winfo_height()
        if w < 100: return
        
        padding = 40
        chart_w = w - (padding * 2)
        chart_h = h - (padding * 2)
        
        modes = ["Cash", "UPI", "Card"]
        vals = []
        for m in modes:
            cur.execute("SELECT SUM(total_amount) FROM bill WHERE payment_method = ?", (m,))
            vals.append(cur.fetchone()[0] or 0.0)
            
        max_val = max(vals) if max(vals) > 0 else 100
        bar_w = chart_w / 5
        spacing = chart_w / 4
        
        colors = [T.PRIMARY, T.PRIMARY_DIM, T.SECONDARY if hasattr(T, 'SECONDARY') else "#00796B"]
        
        for i, val in enumerate(vals):
            x0 = padding + (i + 1) * spacing - (bar_w / 2)
            y0 = (h - padding) - (val / max_val * chart_h)
            x1 = x0 + bar_w
            y1 = h - padding
            
            c.create_rectangle(x0, y0, x1, y1, fill=colors[i], outline="")
            c.create_text((x0 + x1)/2, h - padding + 20, text=modes[i], font=T.FONT_UI, fill=T.TEXT_SUB)
            c.create_text((x0 + x1)/2, y0 - 15, text=f"₹{val:,.0f}", font=T.FONT_SECTION, fill=T.TEXT_ON_LIGHT)

    def time(self):
        string = strftime("%H:%M:%S %p")
        self.clock.config(text=string)
        self.clock.after(1000, self.time)

    def Exit(self):
        for widget in root.winfo_children():
            widget.destroy()
        global page2
        page2 = Admin_Page(root)


class Perishable_Tracker_Page:
    def __init__(self, top=None):
        top.geometry("1920x1080")
        top.state('zoomed')
        top.minsize(1100, 720)
        top.title("Perishable Item Tracker · Real Mart")
        top.configure(bg=T.BG_ROOT)

        self.top = top
        hdr = Frame(top, bg="#9B1C1C", height=64) 
        hdr.pack(fill=X)
        hdr.pack_propagate(False)
        hc = Frame(hdr, bg="#9B1C1C")
        hc.pack(fill=BOTH, expand=True, padx=32, pady=16)
        Label(hc, text="⚠️ CRITICAL PERISHABLE TRACKER", font=T.FONT_SECTION, bg="#9B1C1C", fg=T.WHITE).pack(side=LEFT)
        self.clock = Label(hc, text="", font=T.FONT_UI, bg="#9B1C1C", fg=T.WHITE)
        self.clock.pack(side=RIGHT)

        body = Frame(top, bg=T.BG_ROOT)
        body.pack(fill=BOTH, expand=True, padx=48, pady=32)

        # Legend
        lframe = Frame(body, bg=T.BG_ROOT)
        lframe.pack(fill=X, pady=(0, 24))
        Label(lframe, text="Status Legend:", font=T.FONT_UI, bg=T.BG_ROOT, fg=T.TEXT_SUB).pack(side=LEFT)
        Label(lframe, text=" ■ EXPIRED ", font=T.FONT_UI, bg=T.BG_ROOT, fg="#D32F2F").pack(side=LEFT, padx=15)
        Label(lframe, text=" ■ EXPIRING SOON ", font=T.FONT_UI, bg=T.BG_ROOT, fg="#FFA000").pack(side=LEFT, padx=15)

        Button(lframe, text="Bulk Clear Expired", font=T.FONT_UI, bg="#B71C1C", fg=T.WHITE, command=self.clear_expired, relief=FLAT, padx=20, pady=4).pack(side=RIGHT)
        Button(lframe, text="Back to Hub", font=T.FONT_UI, bg=T.WHITE, fg=T.TEXT_ON_LIGHT, command=self.Exit, relief=FLAT, padx=20, pady=4).pack(side=RIGHT, padx=15)

        # Treeview
        tree_wrap = Frame(body, bg=T.CARD, highlightthickness=1, highlightbackground=T.BORDER_SUBTLE)
        tree_wrap.pack(fill=BOTH, expand=True)
        
        self.tree = ttk.Treeview(tree_wrap, style="RM.Treeview", columns=("ID", "Name", "Cat", "Stock", "MRP", "Expiry", "Days Left"))
        self.tree.pack(fill=BOTH, expand=True)

        for col in self.tree["columns"]:
            self.tree.heading(col, text=col)
            self.tree.column(col, stretch=True, minwidth=100)

        self.tree.column("#0", width=0, stretch=NO)
        self.tree.column("ID", width=100)
        self.tree.column("Name", width=350)
        self.tree.column("Cat", width=180)
        self.tree.column("Expiry", width=180)
        self.tree.column("Days Left", width=180)

        self.tree.tag_configure('expired', background='#D32F2F', foreground='white')
        self.tree.tag_configure('warning', background='#FFA000', foreground='black')
        self.tree.tag_configure('none', background='white', foreground=T.TEXT_ON_LIGHT)

        self.load_data()

    def load_data(self):
        self.tree.delete(*self.tree.get_children())
        cur.execute("SELECT product_id, product_name, product_cat, stock, mrp, expiry_date FROM raw_inventory")
        rows = cur.fetchall()
        
        today = date.today()
        
        for r in rows:
            pid, name, cat, stock, mrp, exp_str = r
            days_left = "N/A"
            tag = ""
            
            if exp_str and exp_str != "N/A":
                try:
                    exp_date = datetime.strptime(exp_str, "%Y-%m-%d").date()
                    delta = (exp_date - today).days
                    days_left = str(delta)
                    if delta < 0:
                        tag = 'expired'
                    elif delta <= 7:
                        tag = 'warning'
                except:
                    days_left = "Invalid Format"

            self.tree.insert("", "end", values=(pid, name, cat, stock, mrp, exp_str, days_left), tags=(tag,))

    def clear_expired(self):
        sure = messagebox.askyesno("Confirm", "Remove all expired items from inventory?", parent=self.top)
        if sure:
            today = str(date.today())
            cur.execute("DELETE FROM raw_inventory WHERE expiry_date < ? AND expiry_date != 'N/A'", [today])
            db.commit()
            self.load_data()
            messagebox.showinfo("Success", "Expired stock removed.")

    def time(self):
        string = strftime("%H:%M:%S %p")
        self.clock.config(text=string)
        self.clock.after(1000, self.time)

    def Exit(self):
        for widget in root.winfo_children():
            widget.destroy()
        global page2
        page2 = Admin_Page(root)

class DatePickerPopup:
    def __init__(self, target_entry):
        self.target = target_entry
        self.now = datetime.now()
        self.year = self.now.year
        self.month = self.now.month
        
        # Setup window
        self.win = Toplevel(target_entry.winfo_toplevel())
        self.win.title("Select Date")
        self.win.geometry("300x340")
        self.win.resizable(False, False)
        self.win.configure(bg=T.BG_ROOT)
        self.win.transient(target_entry.winfo_toplevel())
        self.win.grab_set()
        
        # Position near entry
        x = target_entry.winfo_rootx()
        y = target_entry.winfo_rooty() + target_entry.winfo_height()
        self.win.geometry(f"+{x}+{y}")

        # Top Bar
        hdr = Frame(self.win, bg=T.PRIMARY_DIM, pady=10)
        hdr.pack(fill=X)
        
        Button(hdr, text=" < ", command=self.prev_month, bg=T.PRIMARY_DIM, fg=T.WHITE, relief=FLAT).pack(side=LEFT, padx=10)
        self.title_label = Label(hdr, text="", font=(T.FONT_FAMILY, 10, "bold"), bg=T.PRIMARY_DIM, fg=T.WHITE)
        self.title_label.pack(side=LEFT, expand=True)
        Button(hdr, text=" > ", command=self.next_month, bg=T.PRIMARY_DIM, fg=T.WHITE, relief=FLAT).pack(side=RIGHT, padx=10)
        
        # Days Header
        days_frame = Frame(self.win, bg=T.BG_ROOT)
        days_frame.pack(fill=X, pady=5)
        for day in ["Mo", "Tu", "We", "Th", "Fr", "Sa", "Su"]:
            Label(days_frame, text=day, font=(T.FONT_FAMILY, 8, "bold"), bg=T.BG_ROOT, fg=T.TEXT_SUB, width=4).pack(side=LEFT, expand=True)
            
        # Grid
        self.bt_frame = Frame(self.win, bg=T.WHITE)
        self.bt_frame.pack(fill=BOTH, expand=True, padx=5, pady=5)
        
        self.update_calendar()

    def update_calendar(self):
        for w in self.bt_frame.winfo_children(): w.destroy()
        
        self.title_label.config(text=calendar.month_name[self.month] + " " + str(self.year))
        
        cal = calendar.monthcalendar(self.year, self.month)
        for row, week in enumerate(cal):
            for col, day in enumerate(week):
                if day == 0:
                    Label(self.bt_frame, bg=T.WHITE).grid(row=row, column=col, sticky=NSEW)
                else:
                    btn = Button(self.bt_frame, text=str(day), font=T.FONT_UI_SM, relief=FLAT, bg=T.WHITE,
                               command=lambda d=day: self.select_date(d))
                    btn.grid(row=row, column=col, sticky=NSEW, padx=1, pady=1)
                    
                    # Highlight today
                    if day == self.now.day and self.month == self.now.month and self.year == self.now.year:
                        btn.config(bg=T.PRIMARY_LIGHT, fg=T.WHITE)
                    
                    # Hover effect
                    btn.bind("<Enter>", lambda e, b=btn: b.config(bg=T.BG_ROOT))
                    btn.bind("<Leave>", lambda e, b=btn: b.config(bg=T.WHITE if b.cget("text") != str(self.now.day) else T.PRIMARY_LIGHT))

        for i in range(7): self.bt_frame.columnconfigure(i, weight=1)
        for i in range(6): self.bt_frame.rowconfigure(i, weight=1)

    def prev_month(self):
        self.month -= 1
        if self.month < 1:
            self.month = 12
            self.year -= 1
        self.update_calendar()

    def next_month(self):
        self.month += 1
        if self.month > 12:
            self.month = 1
            self.year += 1
        self.update_calendar()

    def select_date(self, day):
        ds = f"{self.year}-{self.month:02d}-{day:02d}"
        self.target.delete(0, END)
        self.target.insert(0, ds)
        self.win.destroy()

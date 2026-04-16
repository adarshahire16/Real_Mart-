#==================imports===================
import relay

relay.maybe_relaunch_this_script()

import sqlite3
import re
import random
import string
import os
import time
from tkinter import *
from tkinter import messagebox
from tkinter import filedialog
from tkinter import ttk
from time import strftime
from datetime import date, datetime
from tkinter import scrolledtext as tkst
import qrcode
import io
import json
import threading
import urllib.request
import urllib.parse
from PIL import Image, ImageTk, ImageDraw, ImageFont
#============================================

import db_init
import theme as T

T.check_tkinter_or_exit()

db_init.ensure_database()
db = sqlite3.connect(db_init.db_path())
cur = db.cursor()

root = None
biller = None
exit_to_main = None


user = None
passwd = None
fname = None
lname = None
new_user = None
new_passwd = None
cust_name = None
cust_num = None
cust_new_bill = None
cust_search_bill = None
bill_date = None

def init_vars(parent):
    global user, passwd, fname, lname, new_user, new_passwd, cust_name, cust_num, cust_new_bill, cust_search_bill, bill_date
    user = StringVar(parent)
    passwd = StringVar(parent)
    fname = StringVar(parent)
    lname = StringVar(parent)
    new_user = StringVar(parent)
    new_passwd = StringVar(parent)
    cust_name = StringVar(parent)
    cust_num = StringVar(parent)
    cust_new_bill = StringVar(parent)
    cust_search_bill = StringVar(parent)
    bill_date = StringVar(parent)

def start_staff_pos(parent_root, exit_cb):
    global root, biller, exit_to_main, page1, username
    root = parent_root
    biller = parent_root
    exit_to_main = exit_cb
    
    init_vars(root)
    for widget in root.winfo_children():
        widget.destroy()
        
    root.title("Real Mart · Staff")
    T.style_root(root)
    T.setup_ttk(root)
    
    page1 = login_page(root)
    root.bind("<Return>", login)


def random_bill_number(stringLength):
    lettersAndDigits = string.ascii_letters.upper() + string.digits
    strr=''.join(random.choice(lettersAndDigits) for i in range(stringLength-2))
    return ('BB'+strr)

def upload_to_cloud(file_path):
    """Uploads a file to Catbox and returns the download link."""
    try:
        url = "https://catbox.moe/user/api.php"
        boundary = "----WebKitFormBoundary7MA4YWxkTrZu0gW"
        
        with open(file_path, "rb") as f:
            file_content = f.read()
        
        # Prepare multipart/form-data
        parts = [
            f"--{boundary}",
            'Content-Disposition: form-data; name="reqtype"',
            "",
            "fileupload",
            f"--{boundary}",
            'Content-Disposition: form-data; name="fileToUpload"; filename="bill.pdf"',
            "Content-Type: application/pdf",
            "",
            file_content,
            f"--{boundary}--",
            ""
        ]
        
        # Join parts, ensuring bytes
        body = b""
        for part in parts:
            if isinstance(part, str):
                body += part.encode("utf-8") + b"\r\n"
            else:
                body += part + b"\r\n"
        
        req = urllib.request.Request(url, data=body)
        req.add_header("Content-Type", f"multipart/form-data; boundary={boundary}")
        req.add_header("User-Agent", "Mozilla/5.0")
        
        with urllib.request.urlopen(req, timeout=20) as response:
            link = response.read().decode("utf-8").strip()
            if link.startswith("https://"):
                return link
    except Exception as e:
        print(f"Cloud upload failed: {e}")
    return None

def render_receipt_as_pdf(bill_body):
    """Converts the text bill body into a PDF image using Pillow."""
    # Create image canvas
    lines = bill_body.split("\n")
    line_height = 20
    width = 400
    height = max(600, len(lines) * line_height + 100)
    
    img = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(img)
    
    # Try to use a clean monospaced font
    try:
        font = ImageFont.truetype("consola.ttf", 14) # Windows default
    except:
        font = ImageFont.load_default()
        
    y = 40
    for line in lines:
        draw.text((30, y), line, fill="black", font=font)
        y += line_height
        
    # Save as PDF
    pdf_path = os.path.join(os.path.dirname(__file__), "temp_bill.pdf")
    img.save(pdf_path, "PDF", resolution=100.0)
    return pdf_path

def show_digital_bill(parent, bill_no, bill_body):
    """Shows a popup with a QR code that downloads a cloud PDF of the receipt."""
    dlg = Toplevel(parent)
    dlg.title("Cloud Digital Receipt")
    dlg.geometry("400x520")
    dlg.configure(bg=T.BG_ROOT)
    dlg.transient(parent)
    dlg.grab_set()

    wrap = Frame(dlg, bg=T.CARD, padx=20, pady=20)
    wrap.pack(fill=BOTH, expand=True, padx=15, pady=15)
    
    status_label = Label(wrap, text="☁️ Preparing Cloud PDF...", font=T.FONT_SECTION, bg=T.CARD, fg=T.PRIMARY_DIM)
    status_label.pack(pady=(20, 10))
    
    loading_label = Label(wrap, text="This will take a moment...", font=T.FONT_UI_SM, bg=T.CARD, fg=T.TEXT_SUB)
    loading_label.pack()
    
    qr_container = Frame(wrap, bg="white", highlightthickness=1, highlightbackground=T.BORDER_SUBTLE)
    
    def start_upload():
        # 1. Render PDF
        pdf_path = render_receipt_as_pdf(bill_body)
        
        # 2. Upload to Cloud
        cloud_url = upload_to_cloud(pdf_path)
        
        # cleanup
        try: os.remove(pdf_path)
        except: pass
        
        # 3. Update UI on completion
        if cloud_url:
            def update_ui():
                status_label.config(text="✅ Cloud Receipt Ready!", fg=T.TEXT_ON_LIGHT)
                loading_label.config(text="Scan to download PDF instantly.")
                
                qr = qrcode.QRCode(version=1, box_size=8, border=2)
                qr.add_data(cloud_url)
                qr.make(fit=True)
                qr_img = qr.make_image(fill_color="#2b2d42", back_color="white").resize((240, 240))
                
                buffer = io.BytesIO()
                qr_img.save(buffer, format="PNG")
                photo = ImageTk.PhotoImage(data=buffer.getvalue())
                
                qr_container.pack(pady=20)
                qr_label = Label(qr_container, image=photo, bg="white")
                qr_label.image = photo
                qr_label.pack(padx=2, pady=2)
                
                Label(wrap, text=f"Link: {cloud_url}", font=T.FONT_UI_SM, bg=T.CARD, fg=T.PRIMARY_DIM).pack(pady=5)
                
            dlg.after(0, update_ui)
        else:
            def show_error():
                status_label.config(text="❌ Cloud Upload Failed", fg="red")
                loading_label.config(text="Check your internet connection.")
                Button(wrap, text="Close", command=dlg.destroy).pack(pady=20)
            dlg.after(0, show_error)

    # Run upload in background thread to keep UI alive
    threading.Thread(target=start_upload, daemon=True).start()
    
    btn = Button(wrap, text="Done", command=dlg.destroy)
    btn.pack(side=BOTTOM, fill=X, ipady=5)
    T.btn_primary(btn)

def valid_phone(phn):
    if re.match(r"[789]\d{9}$", phn):
        return True
    return False


def prompt_save_bill_copy(parent, bill_no, bill_date, bill_time_short, cust_name, cust_num, payment, bill_body):
    """Modal prompt to save a text copy of the bill (non-blocking after Close)."""
    dlg = Toplevel(parent)
    dlg.title("Save bill copy")
    dlg.configure(bg=T.BG_ROOT)
    dlg.transient(parent)
    dlg.resizable(False, False)
    wrap = Frame(
        dlg,
        bg=T.CARD,
        padx=24,
        pady=22,
        highlightthickness=1,
        highlightbackground=T.WOOD_BORDER,
    )
    wrap.pack(fill=BOTH, expand=True, padx=18, pady=18)
    Label(
        wrap,
        text="Bill recorded",
        font=T.FONT_SECTION,
        bg=T.CARD,
        fg=T.TEXT_ON_LIGHT,
    ).pack(anchor=W)
    Label(
        wrap,
        text="The sale is saved in the database. You can also save a readable copy on this computer.",
        font=T.FONT_UI_SM,
        bg=T.CARD,
        fg=T.TEXT_SUB,
        wraplength=420,
        justify=LEFT,
    ).pack(anchor=W, pady=(8, 16))
    meta = "Bill # {} · {} · {} · {}".format(bill_no, bill_date, bill_time_short, payment)
    Label(wrap, text=meta, font=T.FONT_UI, bg=T.CARD, fg=T.PRIMARY_DIM).pack(anchor=W)

    def do_save():
        default = "Bill_{}.txt".format(bill_no)
        path = filedialog.asksaveasfilename(
            parent=dlg,
            title="Save bill copy",
            defaultextension=".txt",
            filetypes=[("Text file", "*.txt"), ("All files", "*.*")],
            initialfile=default,
        )
        if not path:
            return
        try:
            # We use the bill_body as is, but we can prepend a small meta header if needed for the file.
            # However, since we overhauled bill_body to include the store header, we just write it.
            with open(path, "w", encoding="utf-8") as f:
                f.write(bill_body)
            messagebox.showinfo("Saved", "Bill saved to:\n{}".format(path), parent=dlg)
            dlg.destroy()
        except OSError as e:
            messagebox.showerror("Save failed", str(e), parent=dlg)

    bf = Frame(wrap, bg=T.CARD)
    bf.pack(fill=X, pady=(20, 0))
    b_save = Button(bf, text="Save copy to file…", command=do_save)
    b_save.pack(side=LEFT, padx=(0, 10))
    T.btn_primary(b_save)
    
    # NEW: Digital Delivery Button
    # We pass the full bill_body so it can be encoded in the QR.
    b_digital = Button(bf, text="Digital Receipt (QR)", command=lambda: show_digital_bill(dlg, bill_no, bill_body))
    b_digital.pack(side=LEFT, padx=(0, 10))
    T.btn_secondary(b_digital)

    b_skip = Button(bf, text="Close", command=dlg.destroy)
    b_skip.pack(side=LEFT)
    T.btn_secondary(b_skip)
    dlg.grab_set()
    dlg.wait_window()

def login(Event=None):
    global username
    username = user.get()
    password = passwd.get()

    find_user = "SELECT * FROM employee WHERE emp_id = ? and password = ?"
    cur.execute(find_user, [username, password])
    results = cur.fetchall()
    if results:
        # messagebox.showinfo("Login Page", "The login is successful")
        page1.entry1.delete(0, END)
        page1.entry2.delete(0, END)
        global page2
        root.unbind("<Return>")
        for widget in root.winfo_children():
            widget.destroy()
        global biller
        biller = root
        page2 = bill_window(biller)
        page2.time()
        
        

    else:
        messagebox.showerror("Error", "Incorrect username or password.")
        page1.entry2.delete(0, END)

def logout():
    sure = messagebox.askyesno("End Shift", "Are you sure you want to end your shift?")
    if sure:
        for widget in root.winfo_children():
            widget.destroy()
        global page1
        page1 = login_page(root)

# asset storage
img_refs = {}

class login_page:
    def __init__(self, top=None):
        top.geometry("1920x1080")
        top.state('zoomed')
        top.title("Real Mart Staff · Secure Entry")
        top.minsize(1000, 640)

        wrap = Frame(root, bg=T.BG_ROOT)
        wrap.place(relx=0, rely=0, relwidth=1, relheight=1)

        # Asset loading
        hero_img = T.load_image("hero_green.png", size=(680, 820))
        img_refs['emp_login'] = hero_img

        # Left Column (Hero)
        left_side = Frame(wrap, bg=T.PRIMARY_DIM, width=640)
        left_side.pack(side=LEFT, fill=Y)
        left_side.pack_propagate(False)

        if hero_img:
            lbl_bg = Label(left_side, image=hero_img, bg=T.PRIMARY_DIM)
            lbl_bg.place(relx=0.5, rely=0.5, anchor=CENTER)
        
        Label(
            left_side,
            text="RETAIL\nTERMINAL",
            font=(T.FONT_FAMILY, 54, "bold"),
            bg=T.PRIMARY_DIM,
            fg=T.WHITE,
            justify=LEFT
        ).place(x=60, y=100)

        # Right Column
        right_side = Frame(wrap, bg=T.BG_ROOT)
        right_side.pack(side=LEFT, fill=BOTH, expand=True)

        card = Frame(
            right_side,
            bg=T.CARD,
            highlightthickness=1,
            highlightbackground=T.BORDER_SUBTLE,
            padx=60,
            pady=56,
        )
        card.place(relx=0.5, rely=0.5, anchor=CENTER)

        Label(
            card,
            text="Employee Portal",
            font=T.FONT_TITLE,
            bg=T.CARD,
            fg=T.TEXT_ON_LIGHT,
        ).pack(anchor=W)
        Label(
            card,
            text="Sign in to your station to begin your shift.",
            font=T.FONT_UI,
            bg=T.CARD,
            fg=T.TEXT_SUB,
        ).pack(anchor=W, pady=(8, 40))

        Label(card, text="STAFF ID", font=T.FONT_SECTION, bg=T.CARD, fg=T.TEXT_ON_LIGHT).pack(anchor=W)
        self.entry1 = Entry(card, textvariable=user, width=40, font=(T.FONT_FAMILY, 12))
        self.entry1.pack(anchor=W, pady=(8, 20), ipady=12)
        T.entry_light(self.entry1)

        Label(card, text="PASSWORD", font=T.FONT_SECTION, bg=T.CARD, fg=T.TEXT_ON_LIGHT).pack(anchor=W)
        self.entry2 = Entry(card, textvariable=passwd, show="*", width=40, font=(T.FONT_FAMILY, 12))
        self.entry2.pack(anchor=W, pady=(8, 40), ipady=12)
        T.entry_light(self.entry2)

        self.button1 = Button(card, text="Access Terminal", command=login)
        self.button1.pack(anchor=W, fill=X, ipady=16)
        T.btn_primary(self.button1)
        
        act_row = Frame(card, bg=T.CARD)
        act_row.pack(anchor=W, fill=X, pady=(24, 0))
        
        self.btn_back = Button(act_row, text="← Main Menu", command=lambda: exit_to_main() if exit_to_main else None)
        self.btn_back.pack(side=LEFT)
        T.btn_ghost(self.btn_back)
        




class Item:
    def __init__(self, name, price, qty):
        self.product_name = name
        self.price = price
        self.qty = qty

class Cart:
    def __init__(self):
        self.items = []
        self.dictionary = {}

    def add_item(self, item):
        self.items.append(item)

    def remove_item(self):
        if self.items:
            self.items.pop()

    def remove_item_at(self, index):
        if 0 <= index < len(self.items):
            self.items.pop(index)

    def remove_items(self):
        self.items.clear()

    def total(self):
        total = 0.0
        for i in self.items:
            total += i.price * i.qty
        return total

    def isEmpty(self):
        if len(self.items)==0:
            return True
        
    def allCart(self):
        for i in self.items:
            if (i.product_name in self.dictionary):
                self.dictionary[i.product_name] += i.qty
            else:
                self.dictionary.update({i.product_name:i.qty})
    

def exitt():
    sure = messagebox.askyesno("Exit","Are you sure you want to exit to main menu?", parent=biller)
    if sure == True:
        root.unbind("<Return>")
        if exit_to_main:
            exit_to_main()


class bill_window:
    def __init__(self, top=None):
        try:
            self._init_ui(top)
        except Exception as e:
            import traceback
            err = f"POS Crash during startup:\n\n{str(e)}\n\nTraceback:\n{traceback.format_exc()}"
            print(err)
            messagebox.showerror("POS Startup Error", err)
            raise e

    def _init_ui(self, top):
        self.root = top
        top.geometry("1800x980")
        top.minsize(1280, 800)
        top.resizable(True, True)
        top.title("Real Mart · Smart Terminal POS")
        T.style_root(top)

        # Initialize variables
        self.preview_name = StringVar(value="")
        self.preview_phone = StringVar(value="")
        self.preview_bill = StringVar(value="")
        self.preview_date = StringVar(value="")
        self.preview_payment = StringVar(value="")
        self.preview_time = StringVar(value="")
        self.pay_method = StringVar(value="Cash")
        self.cash_received = StringVar(value="")
        self.card_num_val = StringVar(value="")
        self.card_exp_val = StringVar(value="")
        self.card_name_val = StringVar(value="")
        self.active_upi_id = None
        
        # Reset global session variables
        if 'cust_name' in globals() and cust_name:
            cust_name.set("")
        if 'cust_num' in globals() and cust_num:
            cust_num.set("")
        if 'cust_search_bill' in globals() and cust_search_bill:
            cust_search_bill.set("")
            
        self._grand_total = 0.0
        self.cart = Cart()
        self.state = 1
        self._qr_list = []
        self._qr_index = 0
        self._last_pay_method = "Cash"
        self._qr_timer_id = None
        self._qr_timer_val = 0
        self.current_bill_no = random_bill_number(8)

        hdr = Frame(top, bg=T.PRIMARY_DIM, height=64)
        hdr.pack(fill=X)
        hdr.pack_propagate(False)
        h_inner = Frame(hdr, bg=T.PRIMARY_DIM)
        h_inner.pack(fill=BOTH, expand=True, padx=32, pady=16)

        self.message = Label(
            h_inner,
            text=f"TERMINAL {self.current_bill_no} · {username.upper()}",
            font=T.FONT_SECTION,
            bg=T.PRIMARY_DIM,
            fg=T.WHITE,
        )
        self.message.pack(side=LEFT)

        self.clock = Label(
            h_inner,
            text="",
            font=T.FONT_UI,
            bg=T.PRIMARY_DIM,
            fg=T.WHITE,
        )
        self.clock.pack(side=RIGHT, padx=(20, 10))

        self.button1 = Button(h_inner, text="End Shift", command=logout)
        self.button1.pack(side=RIGHT)
        T.btn_secondary(self.button1)
        self.button1.configure(bg=T.CARD, fg=T.PRIMARY_DIM, padx=20)
        
        def z_out():
            T.update_zoom(-1)
            T.setup_ttk(top)
            for widget in top.winfo_children(): widget.destroy()
            global page2
            page2 = bill_window(top)
            page2.time()
        def z_in():
            T.update_zoom(1)
            T.setup_ttk(top)
            for widget in top.winfo_children(): widget.destroy()
            global page2
            page2 = bill_window(top)
            page2.time()
            
        z2 = Button(h_inner, text="+", command=z_in, width=3)
        z2.pack(side=RIGHT, padx=(0,10))
        T.btn_secondary(z2)
        z1 = Button(h_inner, text="-", command=z_out, width=3)
        z1.pack(side=RIGHT, padx=(10,4))
        T.btn_secondary(z1)
    

        main = Frame(top, bg=T.BG_ROOT, padx=24, pady=20)
        main.pack(fill=BOTH, expand=True)
        
        left = Frame(main, bg=T.CARD, highlightthickness=1, highlightbackground=T.BORDER_SUBTLE, padx=24, pady=24)
        left.pack(side=LEFT, fill=Y, padx=(0, 20))
        left.pack_propagate(False)
        left.configure(width=520)

        Label(left, text="Cart Builder", font=T.FONT_TITLE, bg=T.CARD, fg=T.TEXT_ON_LIGHT).pack(anchor=W)
        Label(left, text="Quick-add products to line items.", font=T.FONT_UI, bg=T.CARD, fg=T.TEXT_SUB).pack(anchor=W, pady=(4, 24))

        text_font = T.FONT_UI
        biller.option_add("*TCombobox*Listbox.font", text_font)
        Label(left, text="Department / Category", font=T.FONT_SECTION, bg=T.CARD, fg=T.TEXT_ON_LIGHT).pack(anchor=W)
        self.combo1 = ttk.Combobox(left, width=60, state="readonly", style="RM.TCombobox", font=text_font)
        self.combo1.pack(fill=X, pady=(8, 24), ipady=6)

        Label(left, text="Select Product", font=T.FONT_SECTION, bg=T.CARD, fg=T.TEXT_ON_LIGHT).pack(anchor=W)
        self.combo3 = ttk.Combobox(left, width=60, state="disabled", style="RM.TCombobox", font=text_font)
        self.combo3.pack(fill=X, pady=(8, 24), ipady=6)

        Label(left, text="Quantity to Add", font=T.FONT_SECTION, bg=T.CARD, fg=T.TEXT_ON_LIGHT).pack(anchor=W)
        self.entry4 = ttk.Entry(left, width=60, state="disabled", style="RM.TEntry", font=text_font)
        self.entry4.pack(fill=X, pady=(8, 20), ipady=6)
        self.entry4.bind("<Return>", lambda e: self.add_to_cart())

        self.qty_label = Label(
            left,
            text="",
            font=T.FONT_UI,
            bg=T.CARD,
            fg=T.PRIMARY_LIGHT,
            anchor=W,
        )
        self.qty_label.pack(anchor=W, pady=(0, 16))

        row_btns = Frame(left, bg=T.CARD)
        row_btns.pack(fill=X, pady=(8, 0))
        self.button7 = Button(row_btns, text="+ Add to cart", command=self.add_to_cart)
        self.button7.pack(side=LEFT, padx=(0, 8), ipady=4, expand=True, fill=X)
        T.btn_primary(self.button7)
        self.button9 = Button(row_btns, text="Remove", command=self.remove_product)
        self.button9.pack(side=LEFT, padx=(0, 8), ipady=4)
        T.btn_secondary(self.button9)
        self.button8 = Button(row_btns, text="Reset", command=self.clear_selection)
        self.button8.pack(side=LEFT)
        T.btn_ghost(self.button8)
        self.button8.configure(bg=T.CARD, fg=T.TEXT_SUB)

        find_category = "SELECT DISTINCT product_cat FROM raw_inventory WHERE product_cat IS NOT NULL AND TRIM(product_cat) != ''"
        cur.execute(find_category)
        result1 = cur.fetchall()
        cat = [row[0] for row in result1]
        self.combo1.configure(values=cat)
        self.combo1.set("") 

        center = Frame(main, bg=T.BG_ROOT)
        center.pack(side=LEFT, fill=BOTH, expand=True, padx=(0, 20))
        center.configure(width=520)
        center.pack_propagate(False)
        
        right = Frame(main, bg=T.BG_ROOT, highlightthickness=1, highlightbackground=T.BORDER_SUBTLE)
        right.pack(side=LEFT, fill=BOTH, expand=True)

        search_row = Frame(center, bg=T.CARD, padx=24, pady=20)
        search_row.pack(side=TOP, fill=X, pady=(0, 16))
        Label(
            search_row,
            text="Query Bill Archive",
            font=T.FONT_SECTION,
            bg=T.CARD,
            fg=T.TEXT_ON_LIGHT,
        ).pack(anchor=W)
        sr = Frame(search_row, bg=T.CARD)
        sr.pack(fill=X, pady=(12, 0))
        self.entry3 = Entry(sr, textvariable=cust_search_bill, width=28)
        self.entry3.pack(side=LEFT, padx=(0, 12), ipady=10)
        T.entry_light(self.entry3)
        self.button2 = Button(sr, text="Fetch", command=self.search_bill)
        self.button2.pack(side=LEFT)
        T.btn_primary(self.button2)

        cust_card = Frame(center, bg=T.CARD, padx=24, pady=20)
        cust_card.pack(side=TOP, fill=X, pady=(0, 16))
        Label(
            cust_card,
            text="Customer Profile",
            font=T.FONT_SECTION,
            bg=T.CARD,
            fg=T.TEXT_ON_LIGHT,
        ).pack(anchor=W)
        grid_c = Frame(cust_card, bg=T.CARD)
        grid_c.pack(fill=X, pady=(16, 0))
        
        Label(grid_c, text="Full Name", font=T.FONT_UI, bg=T.CARD, fg=T.TEXT_SUB).pack(anchor=W)
        self.entry1 = Entry(grid_c, textvariable=cust_name, width=60, font=(T.FONT_FAMILY, 12))
        self.entry1.pack(anchor=W, pady=(6, 16), ipady=12, fill=X)
        T.entry_light(self.entry1)
        
        Label(grid_c, text="Mobile Contact", font=T.FONT_UI, bg=T.CARD, fg=T.TEXT_SUB).pack(anchor=W)
        self.entry2 = Entry(grid_c, textvariable=cust_num, width=60, font=(T.FONT_FAMILY, 12))
        self.entry2.pack(anchor=W, pady=(6, 0), ipady=12, fill=X)
        T.entry_light(self.entry2)

        preview = Frame(
            center,
            bg=T.CARD_SOFT,
            highlightthickness=1,
            highlightbackground=T.BORDER_SUBTLE,
            padx=24,
            pady=20,
        )
        preview.pack(side=TOP, fill=X, pady=(0, 16))
        Label(
            preview,
            text="Active Metadata",
            font=T.FONT_SECTION,
            bg=T.CARD_SOFT,
            fg=T.TEXT_ON_LIGHT,
        ).pack(anchor=W)
        pv = Frame(preview, bg=T.CARD_SOFT)
        pv.pack(fill=X, pady=(12, 0))
        Label(pv, text="Customer", font=T.FONT_UI, bg=T.CARD_SOFT, fg=T.TEXT_SUB).grid(row=0, column=0, sticky=W)
        Label(
            pv,
            textvariable=self.preview_name,
            font=T.FONT_SECTION,
            bg=T.CARD_SOFT,
            fg=T.TEXT_ON_LIGHT,
        ).grid(row=1, column=0, sticky=W, padx=(0, 60))
        Label(pv, text="Phone", font=T.FONT_UI, bg=T.CARD_SOFT, fg=T.TEXT_SUB).grid(row=0, column=1, sticky=W)
        Label(
            pv,
            textvariable=self.preview_phone,
            font=T.FONT_SECTION,
            bg=T.CARD_SOFT,
            fg=T.TEXT_ON_LIGHT,
        ).grid(row=1, column=1, sticky=W)
        Label(pv, text="Bill Number", font=T.FONT_UI, bg=T.CARD_SOFT, fg=T.TEXT_SUB).grid(row=2, column=0, sticky=W, pady=(12, 0))
        Label(
            pv,
            textvariable=self.preview_bill,
            font=T.FONT_SECTION,
            bg=T.CARD_SOFT,
            fg=T.PRIMARY,
        ).grid(row=3, column=0, sticky=W)
        Label(pv, text="Issuance Date", font=T.FONT_UI, bg=T.CARD_SOFT, fg=T.TEXT_SUB).grid(row=2, column=1, sticky=W, pady=(12, 0))
        Label(
            pv,
            textvariable=self.preview_date,
            font=T.FONT_SECTION,
            bg=T.CARD_SOFT,
            fg=T.TEXT_ON_LIGHT,
        ).grid(row=3, column=1, sticky=W)
        Label(pv, text="Settlement", font=T.FONT_UI, bg=T.CARD_SOFT, fg=T.TEXT_SUB).grid(row=4, column=0, sticky=W, pady=(12, 0))
        Label(
            pv,
            textvariable=self.preview_payment,
            font=T.FONT_SECTION,
            bg=T.CARD_SOFT,
            fg=T.TEXT_ON_LIGHT,
        ).grid(row=5, column=0, sticky=W)
        Label(pv, text="Time", font=T.FONT_UI, bg=T.CARD_SOFT, fg=T.TEXT_SUB).grid(row=4, column=1, sticky=W, pady=(12, 0))
        Label(
            pv,
            textvariable=self.preview_time,
            font=T.FONT_SECTION,
            bg=T.CARD_SOFT,
            fg=T.PRIMARY,
        ).grid(row=5, column=1, sticky=W)

        cart_lab = Label(
            right,
            text="Cart Line Items",
            font=T.FONT_SECTION,
            bg=T.BG_ROOT,
            fg=T.TEXT_ON_LIGHT,
            anchor=W,
        )
        cart_lab.pack(side=TOP, fill=X, pady=(0, 6))

        self.tree = ttk.Treeview(right, columns=("Product", "Qty", "Price", "Total"), show="headings", height=12, selectmode="browse")
        self.tree.pack(side=TOP, fill=BOTH, expand=True, pady=(0, 8))
        
        for col in self.tree["columns"]:
            self.tree.heading(col, text=col.upper(), anchor=W)
            self.tree.column(col, stretch=True, minwidth=80)

        self.tree.column("Product", anchor=W, width=320)
        self.tree.column("Qty", anchor=E, width=80)
        self.tree.column("Price", anchor=E, width=120)
        self.tree.column("Total", anchor=E, width=140)
        
        # Grand Total Display
        self.total_label = Label(
            right,
            text="Net Payable: Rs. 0.00",
            font=T.FONT_SECTION,
            bg=T.BG_ROOT,
            fg=T.PRIMARY_DIM,
        )
        self.total_label.pack(side=TOP, anchor=E, pady=(0, 2))
        
        self.gst_label = Label(
            right,
            text="Incl. GST (5%): Rs. 0.00",
            font=T.FONT_UI_SM,
            bg=T.BG_ROOT,
            fg=T.TEXT_SUB,
        )
        self.gst_label.pack(side=TOP, anchor=E, pady=(0, 4))

        Label(right, text="Live Receipt Preview", font=T.FONT_UI_SM, bg=T.BG_ROOT, fg=T.TEXT_SUB).pack(side=TOP, anchor=W, pady=(8, 0))
        self.live_preview = tkst.ScrolledText(right, font=("Courier New", 10), bg=T.WHITE, fg=T.PRIMARY_DIM, height=15, borderwidth=1, relief=FLAT)
        self.live_preview.pack(side=TOP, fill=BOTH, expand=True, pady=(4, 12))
        self.live_preview.configure(state="disabled")

        actions = Frame(right, bg=T.BG_ROOT)
        actions.pack(side=TOP, fill=X)
        actions.columnconfigure(0, weight=1)
        actions.columnconfigure(1, weight=1)
        actions.columnconfigure(2, weight=1)

        # Enlarged Primary Buttons
        actions.columnconfigure(1, weight=1)
        actions.columnconfigure(2, weight=1)
        actions.columnconfigure(3, weight=1)
        
        self.button4 = Button(actions, text="GENERATE BILL", command=self.gen_bill)
        self.button4.grid(row=0, column=1, columnspan=2, sticky="ew", padx=(0, 2), pady=(0, 10), ipady=12)
        T.btn_primary(self.button4)
        self.button4.configure(font=(T.FONT_FAMILY, 12, "bold"))

        self.button5 = Button(actions, text="CLEAR BILL", command=self.clear_bill)
        self.button5.grid(row=1, column=1, columnspan=2, sticky="ew", padx=(0, 2), pady=(0, 2), ipady=8)
        T.btn_secondary(self.button5)
        self.button5.configure(font=T.FONT_UI_SM)

        pay_card = Frame(center, bg=T.CARD, padx=12, pady=10)
        pay_card.pack(side=TOP, fill=X, pady=(0, 2))
        Label(pay_card, text="Payment", font=T.FONT_SECTION, bg=T.CARD, fg=T.TEXT_ON_LIGHT).pack(anchor=W)
        rf = Frame(pay_card, bg=T.CARD)
        rf.pack(fill=X, pady=(2, 0))
        pay_opts = [("Cash", "Cash"), ("UPI / QR", "UPI"), ("Card", "Card")]
        for i, (txt, val) in enumerate(pay_opts):
            rb = Radiobutton(rf, text=txt, variable=self.pay_method, value=val, bg=T.CARD, font=T.FONT_UI_SM, command=self._on_pay_method)
            rb.pack(side=LEFT, padx=(0, 10))

        self.cash_pay_frame = Frame(pay_card, bg=T.CARD)
        # QR Container (Back to Payment Section in middle column)
        self.qr_container = Frame(pay_card, bg=T.CARD)
        # We don't pack it yet; it will be packed by _on_pay_method
        
        self.combo1.bind("<<ComboboxSelected>>", self.get_category)
        
        # Live Binds for Real-time Preview
        cust_name.trace_add("write", lambda *a: self._refresh_live_preview())
        cust_num.trace_add("write", lambda *a: self._refresh_live_preview())
        self.pay_method.trace_add("write", lambda *a: self._refresh_live_preview())
        
        self._on_pay_method()
        self._refresh_live_preview()

    def _on_pay_method(self):
        m = self.pay_method.get()
        
        # Cycle QR if UPI is clicked again
        if m == "UPI" and self._last_pay_method == "UPI":
            self._qr_index += 1
            self._draw_payment_qr()
            return

        self._last_pay_method = m
        # Clean current cash container
        for w in self.cash_pay_frame.winfo_children():
            w.destroy()
            
        if m == "Cash":
            self.cash_pay_frame.pack(fill=X, pady=(4, 0))
            self.qr_container.pack_forget()
            
            Label(self.cash_pay_frame, text="Cash received (Rs.)", font=T.FONT_UI_SM, bg=T.CARD, fg=T.TEXT_SUB).pack(anchor=W, pady=(10, 4))
            ce = Entry(self.cash_pay_frame, textvariable=self.cash_received, width=20)
            ce.pack(anchor=W, ipady=6)
            T.entry_light(ce)
            ce.bind("<KeyRelease>", lambda e: self._update_change_display())
            
            self.change_display = Label(self.cash_pay_frame, text="Change to return: Rs. 0.00", font=T.FONT_UI, bg=T.CARD, fg=T.PRIMARY_LIGHT, anchor=W)
            self.change_display.pack(anchor=W, pady=(8, 0))
            self._update_change_display()
            
        elif m == "Card":
            self.cash_pay_frame.pack(fill=X, pady=(4, 0))
            self.qr_container.pack_forget()
            
            Label(self.cash_pay_frame, text="Card Holder Name", font=T.FONT_UI_SM, bg=T.CARD, fg=T.TEXT_SUB).pack(anchor=W, pady=(2, 2))
            c_name = Entry(self.cash_pay_frame, textvariable=self.card_name_val, width=28)
            c_name.pack(anchor=W, ipady=4, fill=X, padx=(0, 20))
            T.entry_light(c_name)

            Label(self.cash_pay_frame, text="Card Number (16 digits)", font=T.FONT_UI_SM, bg=T.CARD, fg=T.TEXT_SUB).pack(anchor=W, pady=(8, 2))
            c_num = Entry(self.cash_pay_frame, textvariable=self.card_num_val, width=28)
            c_num.pack(anchor=W, ipady=4)
            T.entry_light(c_num)
            
            f = Frame(self.cash_pay_frame, bg=T.CARD)
            f.pack(anchor=W, pady=(8,0))
            Label(f, text="Expiry (MM/YY)", font=T.FONT_UI_SM, bg=T.CARD, fg=T.TEXT_SUB).grid(row=0,column=0, sticky=W)
            c_exp = Entry(f, textvariable=self.card_exp_val, width=12)
            c_exp.grid(row=1,column=0, sticky=W, padx=(0,12), ipady=4)
            T.entry_light(c_exp)
            
            Label(f, text="CVV", font=T.FONT_UI_SM, bg=T.CARD, fg=T.TEXT_SUB).grid(row=0,column=1, sticky=W)
            c_cvv = Entry(f, width=8, show="*")
            c_cvv.grid(row=1,column=1, sticky=W, ipady=4)
            T.entry_light(c_cvv)
            
        elif m == "UPI":
            self.cash_pay_frame.pack_forget()
            self.qr_container.pack(fill=X, pady=(10, 0))
            self._qr_index = 0 # Reset to first on initial switch
            self._draw_payment_qr()
        else:
            self._stop_qr_timer()
            self.cash_pay_frame.pack_forget()
            self.qr_container.pack_forget()
            
    def _draw_payment_qr(self):
        # Stop existing timer
        self._stop_qr_timer()

        # Clear container
        for w in self.qr_container.winfo_children():
            w.destroy()

        # 0. Zero Check
        if self._grand_total <= 0:
            card = Frame(self.qr_container, bg=T.CARD_SOFT, highlightthickness=1, highlightbackground=T.BORDER_SUBTLE, padx=20, pady=20)
            card.pack(fill=X)
            Label(card, text="Cart is empty", font=T.FONT_SECTION, bg=T.CARD_SOFT, fg=T.TEXT_SUB).pack()
            Label(card, text="Please add items to generate payment QR.", font=T.FONT_UI_SM, bg=T.CARD_SOFT, fg=T.TEXT_MUTED).pack(pady=(4,0))
            return
            
        # 1. Fetch active UPI ID from DB
        try:
            cur.execute("SELECT upi_id, filename, payee_name FROM payment_config ORDER BY qr_id ASC")
            options = cur.fetchall()
        except Exception as e:
            print(f"DB Load error: {e}")
            options = []

        if not options:
            card = Frame(self.qr_container, bg=T.CARD, highlightthickness=1, highlightbackground="#FFCCBC", padx=12, pady=12)
            card.pack(fill=X)
            Label(card, text="No UPI ID configured.", font=T.FONT_UI_SM, bg=T.CARD, fg="#D84315").pack()
            return

        # Ensure index is within bounds
        idx = self._qr_index % len(options)
        upi_id, qr_filename, payee_name = options[idx]
        if not upi_id: 
            upi_id = "merchant@upi" # Failsafe
        if not payee_name:
            payee_name = "Real Mart"
            
        display_upi = upi_id
        if len(display_upi) > 28: display_upi = display_upi[:25] + "..."

        card = Frame(self.qr_container, bg=T.CARD, highlightthickness=1, highlightbackground=T.PRIMARY_LIGHT, padx=12, pady=12)
        card.pack(fill=X)
        
        self.active_upi_id = upi_id
        Label(card, text=display_upi, font=T.FONT_SECTION, bg=T.CARD, fg=T.PRIMARY_DIM).pack()
        
        # 2. Generate Dynamic UPI URI
        # upi://pay?pa=商户收款账号&pn=商户名称&am=金额&cu=币种&tn=交易说明
        amount = f"{self._grand_total:.2f}"
        note = f"Bill_{self.current_bill_no}"
        upi_uri = f"upi://pay?pa={upi_id}&pn={payee_name}&am={amount}&cu=INR&tn={note}"
        
        rendered = False
        try:
            # Try dynamic generation with qrcode library
            qr = qrcode.QRCode(version=1, box_size=10, border=2)
            qr.add_data(upi_uri)
            qr.make(fit=True)
            qr_img = qr.make_image(fill_color="black", back_color="white")
            
            # Resize for UI
            from PIL import Image, ImageTk
            qr_img = qr_img.resize((200, 200), Image.Resampling.LANCZOS)
            self.qr_photo = ImageTk.PhotoImage(qr_img)
            
            img_lb = Label(card, image=self.qr_photo, bg=T.WHITE)
            img_lb.pack(pady=(8, 4))
            img_lb.image = self.qr_photo
            rendered = True
            Label(card, text=f"Amount: Rs. {amount}", font=T.FONT_BTN, bg=T.CARD, fg=T.PRIMARY).pack()
        except Exception as e:
            print(f"Dynamic QR Error: {e}")
            # Fallback to static image if configured
            if qr_filename:
                base = os.path.dirname(os.path.abspath(__file__))
                path = os.path.join(base, "images", "qrs", qr_filename)
                if os.path.exists(path):
                    try:
                        from PIL import Image, ImageTk
                        img = Image.open(path).convert("RGB")
                        img.thumbnail((220, 220), Image.Resampling.LANCZOS)
                        self.qr_photo = ImageTk.PhotoImage(img)
                        img_lb = Label(card, image=self.qr_photo, bg=T.WHITE)
                        img_lb.pack(pady=8)
                        img_lb.image = self.qr_photo
                        rendered = True
                    except Exception: pass

        if not rendered:
            fallback = Frame(card, bg=T.CARD_SOFT, padx=10, pady=10)
            fallback.pack(fill=X, pady=8)
            Label(fallback, text="⚠️ Using text payment", font=T.FONT_UI_SM, bg=T.CARD_SOFT, fg="#D32F2F").pack()
            Label(fallback, text="Please pay to the ID above.", font=T.FONT_SMALL, bg=T.CARD_SOFT, fg=T.TEXT_SUB).pack()
        
        Label(card, text="Scan to pay via Any UPI App", font=T.FONT_SMALL, bg=T.CARD, fg=T.TEXT_SUB).pack(pady=(4,0))
        
        # 3. Start Expiry Timer (5 Mins)
        timer_frame = Frame(card, bg=T.CARD)
        timer_frame.pack(pady=(12, 0))
        self.qr_timer_label = Label(timer_frame, text="Expires in: 05:00", font=T.FONT_UI_SM, bg=T.CARD, fg=T.PRIMARY)
        self.qr_timer_label.pack()
        
        self._qr_timer_val = 300
        self._run_qr_timer()

    def _stop_qr_timer(self):
        if self._qr_timer_id:
            self.root.after_cancel(self._qr_timer_id)
            self._qr_timer_id = None

    def _run_qr_timer(self):
        if self._qr_timer_val <= 0:
            # Expire
            for w in self.qr_container.winfo_children():
                if isinstance(w, Frame): # The QR card
                    for child in w.winfo_children():
                        if isinstance(child, Label) and child.cget("image"):
                            child.configure(image="", text="EXPIRED", font=T.FONT_HERO, fg="#B71C1C", height=5)
                        if "timer" in str(child) or (isinstance(child, Label) and "Expires" in child.cget("text")):
                             child.configure(text="Payment link expired. Please refresh.", fg="#B71C1C", font=T.FONT_UI_SM)
            return

        self._qr_timer_val -= 1
        mins, secs = divmod(self._qr_timer_val, 60)
        time_str = f"Expires in: {mins:02d}:{secs:02d}"
        
        try:
            self.qr_timer_label.config(text=time_str)
            # Change color to warning if under 1 minute
            if self._qr_timer_val < 60:
                self.qr_timer_label.config(fg="#D32F2F")
        except Exception: pass # Frame might be destroyed

        self._qr_timer_id = self.root.after(1000, self._run_qr_timer)

    def _update_change_display(self):
        if self.pay_method.get() != "Cash":
            return
        try:
            tendered = float(self.cash_received.get().strip() or "0")
        except ValueError:
            self.change_display.configure(text="Enter a valid cash amount", fg=T.TEXT_SUB)
            return
        g = self._grand_total
        ch = tendered - g
        if ch >= 0:
            self.change_display.configure(
                text="Change to return: Rs. {:.2f}".format(ch),
                fg=T.PRIMARY_LIGHT,
            )
        else:
            self.change_display.configure(
                text="Amount still due: Rs. {:.2f}".format(-ch),
                fg="#c0392b",
            )

    def get_category(self, Event):
        self.combo3.configure(state="readonly")
        self.combo3.set("")
        cat = self.combo1.get().strip()
        find_product = (
            "SELECT product_name FROM raw_inventory WHERE TRIM(product_cat) = ? ORDER BY product_name"
        )
        cur.execute(find_product, [cat])
        result3 = cur.fetchall()
        pro = [row[0] for row in result3]
        self.combo3.configure(values=pro)
        self.combo3.bind("<<ComboboxSelected>>", self.show_qty)
        self.entry4.configure(state="disabled")
        self.qty_label.configure(text="", bg=T.CARD)

    def show_qty(self, Event):
        product_name = self.combo3.get()
        if not product_name:
            return
        self.entry4.configure(state="normal")
        find_qty = "SELECT stock FROM raw_inventory WHERE product_name = ?"
        cur.execute(find_qty, [product_name])
        results = cur.fetchone()
        if results:
            self.qty_label.configure(
                text="In stock: {}".format(results[0]),
                fg=T.PRIMARY,
                bg=T.CARD,
            )
        else:
            self.qty_label.configure(text="Product no found", fg="#c0392b")

    def add_to_cart(self):
        if self.state == 0:
            self.clear_bill()
            
        product_name = self.combo3.get()
        if product_name != "":
            product_qty = self.entry4.get()
            find_mrp = "SELECT mrp, stock FROM raw_inventory WHERE product_name = ?"
            cur.execute(find_mrp, [product_name])
            results = cur.fetchall()
            if not results:
                return
            stock = results[0][1]
            mrp = results[0][0]
            if product_qty.isdigit() == True:
                req_qty = int(product_qty)
                if req_qty > stock:
                    req_qty = stock
                    if req_qty <= 0:
                        messagebox.showerror("Out of Stock", "Product is completely out of stock.", parent=biller)
                        return
                    messagebox.showinfo("Limit Reached", f"Only {stock} available. Added {stock} to cart.", parent=biller)
                
                sp = mrp * req_qty
                item = Item(product_name, mrp, req_qty)
                self.cart.add_item(item)
                # DISPLAY: Show Product, Qty, Unit Price, and Line Total
                self.tree.insert("", END, values=(product_name, req_qty, f"{mrp:.2f}", f"{sp:.2f}"))
                self.clear_selection()
                self.update_total()
                self._refresh_live_preview()
            else:
                messagebox.showerror("Oops!", "Invalid quantity.", parent=biller)
        else:
            messagebox.showerror("Oops!", "Choose a product.", parent=biller)

    def remove_product(self):
        selected = self.tree.selection()
        if not selected:
            if len(self.tree.get_children()) > 0:
                selected = (self.tree.get_children()[-1],)
            else:
                messagebox.showerror("Oops!", "Cart is empty", parent=biller)
                return

        for sel in selected:
            idx = self.tree.index(sel)
            self.cart.remove_item_at(idx)
            self.tree.delete(sel)
        self.update_total()
        self._refresh_live_preview()

    def update_total(self):
        self._grand_total = self.cart.total()
        
        # Calculate 5% inclusive GST
        tax_rate = 0.05
        base_amt = self._grand_total / (1 + tax_rate)
        total_tax = self._grand_total - base_amt
        
        self.total_label.configure(text=f"Net Payable: Rs. {self._grand_total:.2f}")
        self.gst_label.configure(text=f"Incl. GST (5%): Rs. {total_tax:.2f}")
        
        self._update_change_display()
        if self.pay_method.get() == "UPI":
            self._draw_payment_qr()

    def total_bill(self):
        self.update_total()
        self._refresh_live_preview()

    def _refresh_live_preview(self):
        # Synchronize labels
        self.preview_name.set(cust_name.get() or "Cash Customer")
        self.preview_phone.set(cust_num.get() or "N/A")
        self.preview_bill.set(self.current_bill_no)
        self.preview_date.set(str(date.today()))
        self.preview_payment.set(self.pay_method.get())
        self.preview_time.set(datetime.now().strftime("%H:%M:%S"))

        # Build preview text
        width = 44
        line = "─" * width + "\n"
        preview = "REAL MART - PREVIEW".center(width) + "\n"
        preview += "TAX INVOICE (DRAFT)".center(width) + "\n"
        preview += line
        preview += f"Bill #: {self.current_bill_no}\n"
        preview += f"Cust  : {self.preview_name.get()}\n"
        preview += f"Mode  : {self.preview_payment.get()}\n"
        preview += line
        preview += "%-20s %3s %8s %9s\n" % ("Item", "Qty", "Price", "Total")
        preview += line
        
        for child in self.tree.get_children():
            val = self.tree.item(child, 'values')
            name, qty, prc, tot = val
            d_name = (name[:18] + '..') if len(name) > 20 else name
            preview += "%-20s %3s %8.2f %9.2f\n" % (d_name, qty, float(prc), float(tot))
        
        preview += line
        tax_rate = 0.05
        base_amt = self._grand_total / (1 + tax_rate)
        total_tax = self._grand_total - base_amt
        preview += "%-30s %12.2f\n" % ("Base Amount:", base_amt)
        preview += "%-30s %12.2f\n" % ("GST (5%):", total_tax)
        preview += "%-30s %12.2f\n" % ("NET PAYABLE:", self._grand_total)
        preview += line
        
        self.live_preview.configure(state="normal")
        self.live_preview.delete(1.0, END)
        self.live_preview.insert(END, preview)
        self.live_preview.configure(state="disabled")
        self.live_preview.see(END)


    def gen_bill(self):
        if self.state == 0:
            messagebox.showinfo("Wait", "This bill is already generated.", parent=biller)
            return

        if cust_name.get() == "":
            messagebox.showerror("Oops!", "Please enter a name.", parent=biller)
        elif cust_num.get() == "":
            messagebox.showerror("Oops!", "Please enter a number.", parent=biller)
        elif not valid_phone(cust_num.get()):
            messagebox.showerror("Oops!", "Please enter a valid number.", parent=biller)
        elif self.cart.isEmpty():
            messagebox.showerror("Oops!", "Cart is empty.", parent=biller)
        else:
            payment = self.pay_method.get()
            bill_no = self.current_bill_no
            bill_time_db = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            bill_time_short = datetime.now().strftime("%H:%M:%S")

            # NEW: Calculate the authoritative total from the Tree (UI source of truth)
            # This ensures the printed bill and database always match perfectly.
            item_total_sum = 0.0
            item_count = 0
            temp_lines = ""
            for child in self.tree.get_children():
                val = self.tree.item(child, 'values')
                name = val[0]
                qty_str = val[1]
                unit_price_str = val[2]
                try:
                    qty = float(qty_str)
                    price = float(unit_price_str)
                except: continue
                line_total = qty * price
                item_total_sum += line_total
                item_count += 1
                display_name = (name[:18] + '..') if len(name) > 20 else name
                temp_lines += "%-20s %3.0f %8.2f %9.2f\n" % (display_name, qty, price, line_total)

            # Synchronize authoritative 'grand' total
            grand = item_total_sum

            # Cash math validation now uses the authoritative 'grand'
            cash_t = 0.0
            chg = 0.0
            if payment == "Cash":
                raw = self.cash_received.get().strip()
                if not raw:
                    messagebox.showerror("Oops!", "Enter cash received.", parent=biller)
                    return
                try:
                    cash_t = float(raw)
                except ValueError:
                    messagebox.showerror("Oops!", "Invalid cash amount.", parent=biller)
                    return
                if cash_t < grand:
                    messagebox.showerror("Oops!", f"Insufficient cash (Total: Rs. {grand:.2f})", parent=biller)
                    return
                chg = cash_t - grand
            
            elif payment == "Card":
                cname = self.card_name_val.get().strip()
                cnum = self.card_num_val.get().strip()
                cexp = self.card_exp_val.get().strip()
                if not cname:
                    messagebox.showerror("Oops!", "Enter Card Holder Name.", parent=biller)
                    return
                if not cnum or not cnum.isdigit() or len(cnum) != 16:
                    messagebox.showerror("Oops!", "Enter a valid 16-digit card number.", parent=biller)
                    return
                if not cexp or "/" not in cexp or len(cexp) != 5:
                    messagebox.showerror("Oops!", "Enter a valid expiry (MM/YY).", parent=biller)
                    return

            # Prepare realistic receipt text
            width = 44
            line = "─" * width + "\n"
            
            # 1. Store Header
            bill_body = "REAL MART".center(width) + "\n"
            bill_body += "123, Fresh Street, Green City".center(width) + "\n"
            bill_body += "Phone: +91 98765 43210".center(width) + "\n"
            bill_body += "GSTIN: 27AAACR1234A1Z5".center(width) + "\n"
            bill_body += line
            bill_body += "TAX INVOICE".center(width) + "\n"
            bill_body += line
            
            # 2. Bill Metadata
            bill_body += f"Bill #: {bill_no}\n"
            bill_body += f"Date  : {date.today()} {bill_time_short}\n"
            bill_body += f"Cust  : {cust_name.get()}\n"
            bill_body += f"Phone : {cust_num.get()}\n"
            bill_body += f"Cashier: {username}\n"
            bill_body += line
            
            # 3. Table Header
            bill_body += "%-20s %3s %8s %9s\n" % ("Item", "Qty", "Price", "Total")
            bill_body += line
            bill_body += temp_lines
            bill_body += line
            
            # 4. Financials (Tax Calculation)
            tax_rate = 0.05
            base_amt = grand / (1 + tax_rate)
            total_tax = grand - base_amt
            cgst = total_tax / 2
            sgst = total_tax / 2
            
            bill_body += "%-30s %12.2f\n" % ("Total Item Value:", grand)
            bill_body += "%-30s %12.2f\n" % ("Base Amount:", base_amt)
            bill_body += "%-30s %12.2f\n" % ("CGST (2.5%):", cgst)
            bill_body += "%-30s %12.2f\n" % ("SGST (2.5%):", sgst)
            bill_body += line
            bill_body += "%-30s %12.2f\n" % ("NET PAYABLE:", grand)
            bill_body += line
            
            # 6. Footer & Payment Details
            bill_body += f"Items Count: {item_count}\n"
            bill_body += f"Payment Mode: {payment}\n"
            if payment == "Cash":
                bill_body += f"Cash Tendered: Rs. {cash_t:.2f}\n"
                bill_body += f"Change Return: Rs. {chg:.2f}\n"
            elif payment == "Card":
                masked = "**** **** **** " + self.card_num_val.get()[-4:]
                bill_body += f"Card Holder  : {self.card_name_val.get().upper()}\n"
                bill_body += f"Card No      : {masked}\n"
            elif payment == "UPI":
                bill_body += f"UPI ID Used  : {self.active_upi_id}\n"
            
            bill_body += line
            bill_body += "THANK YOU FOR SHOPPING!".center(width) + "\n"
            bill_body += "Items once sold are not returnable.".center(width) + "\n"
            bill_body += "Visit again!".center(width) + "\n"
            bill_body += line
            
            # Save to Database
            insert = (
                "INSERT INTO bill(bill_no, date, customer_name, customer_no, bill_details, "
                "payment_method, cash_tendered, change_amount, bill_time, card_no, card_holder, card_expiry, upi_id_used, total_amount) "
                "VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)"
            )
            cur.execute(
                insert,
                [
                    bill_no,
                    str(date.today()),
                    cust_name.get(),
                    cust_num.get(),
                    bill_body,
                    payment,
                    cash_t if payment == "Cash" else None,
                    chg if payment == "Cash" else None,
                    bill_time_db,
                    self.card_num_val.get() if payment == "Card" else None,
                    self.card_name_val.get() if payment == "Card" else None,
                    self.card_exp_val.get() if payment == "Card" else None,
                    self.active_upi_id if payment == "UPI" else None,
                    grand
                ],
            )
            
            # Update Inventory
            self.cart.allCart()
            for name, qty in self.cart.dictionary.items():
                cur.execute("UPDATE raw_inventory SET stock = stock - ? WHERE product_name = ?", [qty, name])
            
            db.commit()
            
            messagebox.showinfo("Success!!", "Bill generated.", parent=biller)
            prompt_save_bill_copy(
                biller,
                bill_no,
                str(date.today()),
                bill_time_short,
                cust_name.get(),
                cust_num.get(),
                payment,
                bill_body,
            )
            self.clear_bill()

    def clear_bill(self):
        self._stop_qr_timer()
        self.pay_method.set("Cash")
        self._on_pay_method()
        
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        self.current_bill_no = random_bill_number(8)
            
        self.cart.remove_items()
        self.cart.dictionary.clear()
        self.state = 1
        self.total_label.configure(text="Net Payable: Rs. 0.00")
        self.gst_label.configure(text="Incl. GST (5%): Rs. 0.00")
        self.cash_received.set("")
        self.active_upi_id = None
        self._grand_total = 0.0
        self._refresh_live_preview()
        self._update_change_display()
        self.clear_selection()
        
        # Reset preview labels
        self.preview_name.set("")
        self.preview_phone.set("")
        self.preview_bill.set("")
        self.preview_date.set("")
        self.preview_payment.set("")
        self.preview_time.set("")
        
        # Reset input entry variables (Global StringVars)
        if 'cust_name' in globals() and cust_name:
            cust_name.set("")
        if 'cust_num' in globals() and cust_num:
            cust_num.set("")
        if 'cust_search_bill' in globals() and cust_search_bill:
            cust_search_bill.set("")
        self.card_num_val.set("")
        self.card_exp_val.set("")
        self.card_name_val.set("")

    def clear_selection(self):
        self.entry4.delete(0, END)
        self.combo1.configure(state="readonly")
        self.combo3.configure(state="readonly")
        self.combo1.set("")
        self.combo3.set("")
        self.combo3.configure(state="disabled")
        self.entry4.configure(state="disabled")
        self.qty_label.configure(text="", fg=T.TEXT_SUB, bg=T.CARD)
             
    def search_bill(self):
        find_bill = "SELECT * FROM bill WHERE bill_no = ?"
        cur.execute(find_bill, [cust_search_bill.get().rstrip()])
        results = cur.fetchall()
        if results:
            row = db_init.parse_bill_row(results[0])
            self.clear_bill()
            cust_name.set(row["customer_name"])
            cust_num.set(row["customer_no"])
            self.preview_name.set(row["customer_name"])
            self.preview_phone.set(row["customer_no"])
            self.preview_bill.set(row["bill_no"])
            self.preview_date.set(row["date"])
            self.preview_payment.set(row["payment_method"] or "Cash")
            bt = row["bill_time"] or ""
            if bt and len(bt) >= 19:
                self.preview_time.set(bt[11:19])
            else:
                self.preview_time.set(bt)

            # For viewing old bills, we can show a pop-up with details or temporarily fill the tree?
            # Treeview is for NEW bills. For historical view, let's use a popup.
            hist_win = Toplevel(biller)
            hist_win.title(f"Bill Detail - {row['bill_no']}")
            hist_win.geometry("500x600")
            hist_win.configure(bg=T.BG_ROOT)
            txt = tkst.ScrolledText(hist_win, font=("Consolas", 10), bg=T.CARD, fg=T.TEXT_ON_LIGHT)
            txt.pack(fill=BOTH, expand=True, padx=10, pady=10)
            txt.insert(END, row["bill_details"])
            txt.configure(state="disabled")

            self.entry1.configure(state="disabled")
            self.entry2.configure(state="disabled")
            self.state = 0
        else:
            messagebox.showerror("Error!!", "Bill not found.", parent=biller)
            self.entry3.delete(0, END)
            
    def time(self):
        string = strftime("%H:%M:%S %p")
        self.clock.config(text=string)
        self.clock.after(1000, self.time)






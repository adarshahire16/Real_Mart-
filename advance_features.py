import re

def refactor_employee():
    with open('employee.py', 'r', encoding='utf-8') as f:
        src = f.read()

    # 1. Zoom logic removal from login, and addition to bill_window
    # Find Z-buttons added previously in login_page
    src = re.sub(r'        def z_out\(\):.*?T\.btn_secondary\(z1\)', '', src, flags=re.DOTALL)
    
    # Add Zoom to bill_window
    z_btns_bill = """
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
            
        z2 = Button(h_inner, text="+", command=z_in, width=2)
        z2.pack(side=RIGHT, padx=(0,4))
        T.btn_secondary(z2)
        z1 = Button(h_inner, text="-", command=z_out, width=2)
        z1.pack(side=RIGHT, padx=(4,2))
        T.btn_secondary(z1)
    """
    src = src.replace('        self.button1.configure(bg=T.CARD, fg=T.PRIMARY_DIM)', 
                      '        self.button1.configure(bg=T.CARD, fg=T.PRIMARY_DIM)' + z_btns_bill)

    # 2. Auto-Clear fix
    # remove the state=disabled crap and self.state=0
    src = re.sub(r'                    self\.entry1\.configure\(state="disabled".*?self\.state = 0\n+', 
                 '                    self.clear_bill()\n', src, flags=re.DOTALL)
    
    # Update clear_bill cart operations
    cart_clear_replace = '''        self.Scrolledtext1.configure(state="normal")
        self.Scrolledtext1.delete(1.0, END)
        self.Scrolledtext1.configure(state="disabled")
        try: self.cart.items.clear()
        except: pass
        self.cart.dictionary.clear()
        self.state = 1
        self.clear_selection()
'''
    src = re.sub(r'        self\.Scrolledtext1\.configure\(state="normal"\)\n        self\.Scrolledtext1\.delete\(1\.0, END\).*?self\.cart\.dictionary\.clear\(\)\n        self\.state = 1',
                 cart_clear_replace, src, flags=re.DOTALL)

    # 3. Smart Inventory
    smart_inv = '''                if product_qty.isdigit()==True:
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
                    self.Scrolledtext1.configure(state="normal")
                    bill_text = "{}\\t\\t\\t\\t\\t\\t{}\\t\\t\\t\\t\\t   {}\\n".format(product_name, req_qty, sp)
                    self.Scrolledtext1.insert('insert', bill_text)
                    self.Scrolledtext1.configure(state="disabled")
                else:
                    messagebox.showerror("Oops!", "Invalid quantity.", parent=biller)'''
    src = re.sub(r'                if product_qty\.isdigit\(\)==True:.*?messagebox\.showerror\("Oops!", "Invalid quantity\.", parent=biller\)',
                 smart_inv, src, flags=re.DOTALL)

    # 4. Payment method Net Banking removal
    src = src.replace('("Net Banking", "Net Banking"),', '')

    # 5. Overhaul Realistic Card UI & QR in _on_pay_method
    new_pay_method = '''    def _on_pay_method(self):
        m = self.pay_method.get()
        # Clean current cash container
        for w in self.cash_pay_frame.winfo_children():
            w.destroy()
            
        if m == "Cash":
            self.cash_pay_frame.pack(fill=X, pady=(4, 0))
            self.qr_outer.pack_forget()
            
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
            self.qr_outer.pack_forget()
            
            Label(self.cash_pay_frame, text="Card Number", font=T.FONT_UI_SM, bg=T.CARD, fg=T.TEXT_SUB).pack(anchor=W, pady=(2, 2))
            c_num = Entry(self.cash_pay_frame, width=24)
            c_num.pack(anchor=W, ipady=4)
            T.entry_light(c_num)
            
            f = Frame(self.cash_pay_frame, bg=T.CARD)
            f.pack(anchor=W, pady=(6,0))
            Label(f, text="Expiry", font=T.FONT_UI_SM, bg=T.CARD, fg=T.TEXT_SUB).grid(row=0,column=0, sticky=W)
            c_exp = Entry(f, width=10)
            c_exp.grid(row=1,column=0, sticky=W, padx=(0,8), ipady=4)
            T.entry_light(c_exp)
            Label(f, text="CVV", font=T.FONT_UI_SM, bg=T.CARD, fg=T.TEXT_SUB).grid(row=0,column=1, sticky=W)
            c_cvv = Entry(f, width=6, show="*")
            c_cvv.grid(row=1,column=1, sticky=W, ipady=4)
            T.entry_light(c_cvv)
            
        elif m == "UPI":
            self.cash_pay_frame.pack_forget()
            self.qr_outer.pack(fill=X, pady=(4, 0))
            self._draw_payment_qr()
        else:
            self.cash_pay_frame.pack_forget()
            self.qr_outer.pack_forget()
            
    def _draw_payment_qr(self):
        c = self.qr_canvas
        c.delete("all")
        import os
        from PIL import Image, ImageTk
        qr_path = "payment_qr.png"
        if os.path.exists(qr_path):
            try:
                img = Image.open(qr_path)
                img = img.resize((168, 168), Image.Resampling.LANCZOS)
                self.qr_photo = ImageTk.PhotoImage(img)
                c.create_image(0, 0, image=self.qr_photo, anchor=NW)
                return
            except Exception:
                pass
        self._draw_dummy_qr()

    def _draw_dummy_qr(self):'''
    
    src = re.sub(r'    def _on_pay_method\(self\):.*?def _draw_dummy_qr\(self\):', new_pay_method, src, flags=re.DOTALL)
    
    # Fix the UI instantiation to bypass empty frame creation properly
    src = re.sub(r'        self\.cash_pay_frame = Frame.*?self\.change_display\.pack\(anchor=W, pady=\(8, 0\)\)', '        self.cash_pay_frame = Frame(pay_card, bg=T.CARD)', src, flags=re.DOTALL)
    
    # In initial loading of _on_pay_method... change the dummy call to actual
    src = src.replace('self._draw_dummy_qr()', 'self._draw_payment_qr()', 1) 

    with open('employee.py', 'w', encoding='utf-8') as f:
        f.write(src)

def refactor_admin():
    with open('admin.py', 'r', encoding='utf-8') as f:
        src = f.read()

    # 1. Zoom remove from login
    src = re.sub(r'        def z_out\(\):.*?T\.btn_secondary\(z1\)', '', src, flags=re.DOTALL)
    
    # 2. Zoom add to Admin Hub & QR Config
    admin_hdr_addition = """
        def upload_qr():
            from tkinter import filedialog
            from PIL import Image
            import shutil
            import os
            path = filedialog.askopenfilename(title="Select QR Image", filetypes=[("Image Files", "*.png *.jpg *.jpeg *.bmp")])
            if path:
                try:
                    img = Image.open(path)
                    img.verify()
                    shutil.copy(path, "payment_qr.png")
                    from tkinter import messagebox
                    messagebox.showinfo("Success", "Payment QR Code updated successfully!", parent=adm)
                except Exception as e:
                    from tkinter import messagebox
                    messagebox.showerror("Error", f"Failed to load image: {e}", parent=adm)
                    
        qr_btn = Button(hdr_inner, text="Update Store QR", command=upload_qr)
        qr_btn.pack(side=RIGHT, padx=(0, 16))
        T.btn_secondary(qr_btn)
        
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
            
        z2 = Button(hdr_inner, text="+", command=z_in, width=2)
        z2.pack(side=RIGHT, padx=(0,4))
        T.btn_secondary(z2)
        z1 = Button(hdr_inner, text="-", command=z_out, width=2)
        z1.pack(side=RIGHT, padx=(4,2))
        T.btn_secondary(z1)
    """
    
    src = src.replace('        T.btn_secondary(self.btn_logout)', '        T.btn_secondary(self.btn_logout)' + admin_hdr_addition)
    
    with open('admin.py', 'w', encoding='utf-8') as f:
        f.write(src)

if __name__ == '__main__':
    refactor_employee()
    refactor_admin()

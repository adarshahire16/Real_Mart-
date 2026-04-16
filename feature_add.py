import re

def refactor_main():
    with open('main.py', 'r', encoding='utf-8') as f:
        src = f.read()

    # Add zoom buttons to main menu footer
    zoom_btns = """
    zoom_f = tk.Frame(footer, bg=T.BG_ROOT)
    zoom_f.pack(side=tk.RIGHT, padx=(0, 16))
    
    def do_zoom_out():
        T.update_zoom(-1)
        T.setup_ttk(main)
        render_main_menu()
    def do_zoom_in():
        T.update_zoom(1)
        T.setup_ttk(main)
        render_main_menu()
        
    zb1 = tk.Button(zoom_f, text="-", command=do_zoom_out, font=T.FONT_BTN, bg=T.CARD, fg=T.TEXT_SUB, width=3)
    zb1.pack(side=tk.LEFT, padx=4)
    zb2 = tk.Button(zoom_f, text="+", command=do_zoom_in, font=T.FONT_BTN, bg=T.CARD, fg=T.TEXT_SUB, width=3)
    zb2.pack(side=tk.LEFT, padx=4)
"""
    src = src.replace('    exit_btn.pack(side=tk.RIGHT)', '    exit_btn.pack(side=tk.RIGHT)' + zoom_btns)
    with open('main.py', 'w', encoding='utf-8') as f:
        f.write(src)

def refactor_employee():
    with open('employee.py', 'r', encoding='utf-8') as f:
        src = f.read()

    # 1. Login page back button and zoom
    login_btn_add = """
        act_row = Frame(card, bg=T.CARD)
        act_row.pack(anchor=W, fill=X, pady=(16, 0))
        
        self.btn_back = Button(act_row, text="← Back to Main", command=lambda: exit_to_main() if exit_to_main else None)
        self.btn_back.pack(side=LEFT, ipady=4)
        T.btn_ghost(self.btn_back)
        
        def z_out():
            T.update_zoom(-1)
            T.setup_ttk(top)
            for widget in top.winfo_children(): widget.destroy()
            global page1
            page1 = login_page(top)
            top.bind("<Return>", login)
        def z_in():
            T.update_zoom(1)
            T.setup_ttk(top)
            for widget in top.winfo_children(): widget.destroy()
            global page1
            page1 = login_page(top)
            top.bind("<Return>", login)
            
        z2 = Button(act_row, text="+", command=z_in, width=3)
        z2.pack(side=RIGHT, padx=2)
        T.btn_secondary(z2)
        z1 = Button(act_row, text="-", command=z_out, width=3)
        z1.pack(side=RIGHT, padx=2)
        T.btn_secondary(z1)
"""
    src = src.replace('''        self.button1 = Button(card, text="Sign in", command=login)
        self.button1.pack(anchor=W, fill=X, ipady=12)
        T.btn_primary(self.button1)''', '''        self.button1 = Button(card, text="Sign in", command=login)
        self.button1.pack(anchor=W, fill=X, ipady=12)
        T.btn_primary(self.button1)''' + login_btn_add)

    # 2. Fix <Return> unbind in login
    src = src.replace('''        global page2
        for widget in root.winfo_children():
            widget.destroy()''', '''        global page2
        root.unbind("<Return>")
        for widget in root.winfo_children():
            widget.destroy()''')

    # 3. Restructure POS bill_window into 3 columns
    # We replace from "main = Frame(biller" up to "biller.option_add("
    three_cols = '''        main = Frame(biller, bg=T.BG_ROOT)
        main.pack(fill=BOTH, expand=True, padx=16, pady=12)
        main.columnconfigure(0, minsize=300, weight=0)
        main.columnconfigure(1, minsize=320, weight=0)
        main.columnconfigure(2, weight=1)
        main.rowconfigure(0, weight=1)

        left = Frame(
            main,
            bg=T.CARD,
            highlightthickness=1,
            highlightbackground=T.ORANGE,
            padx=16,
            pady=16,
        )
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 12))
        left.grid_propagate(False)
        left.configure(width=340)

        Label(left, text="Build the cart", font=T.FONT_TITLE, bg=T.CARD, fg=T.TEXT_ON_LIGHT).pack(anchor=W)
        Label(left, text="Category → product → quantity", font=T.FONT_UI_SM, bg=T.CARD, fg=T.TEXT_SUB).pack(anchor=W, pady=(4, 12))'''
    
    src = re.sub(r'        main = Frame\(biller, bg=T\.BG_ROOT\).*?fg=T\.TEXT_SUB,\n        \)\.pack\(anchor=W, pady=\(4, 12\)\)', three_cols, src, flags=re.DOTALL)
    
    # Map right to center, and create actual right
    right_map = '''        center = Frame(main, bg=T.BG_ROOT)
        center.grid(row=0, column=1, sticky="nsew", padx=(0, 12))
        center.columnconfigure(0, weight=1)

        right = Frame(main, bg=T.BG_ROOT)
        right.grid(row=0, column=2, sticky="nsew")
        right.columnconfigure(0, weight=1)
        right.rowconfigure(1, weight=1)
'''
    src = re.sub(r'        right = Frame\(main, bg=T\.BG_ROOT\)\n        right\.grid\(row=0, column=1, sticky="nsew"\)\n        right\.columnconfigure\(0, weight=1\)\n        # Row indices.*?right\.rowconfigure\(4, weight=1\)', right_map, src, flags=re.DOTALL)
    
    # Update search, cust_card, preview, pay_card to use center frame
    src = src.replace('search_row = Frame(right', 'search_row = Frame(center')
    src = src.replace('cust_card = Frame(right', 'cust_card = Frame(center')
    src = src.replace('preview = Frame(\n            right', 'preview = Frame(\n            center')
    src = src.replace('pay_card = Frame(right', 'pay_card = Frame(center')
    
    # Line items to the right frame
    src = src.replace('cart_lab.grid(row=3, column=0, sticky="w", pady=(0, 6))', 'cart_lab.grid(row=0, column=0, sticky="w", pady=(0, 6))')
    src = src.replace('self.Scrolledtext1.grid(row=4, column=0, sticky="nsew", pady=(0, 8))', 'self.Scrolledtext1.grid(row=1, column=0, sticky="nsew", pady=(0, 8))')

    # Actions to right frame, bottom
    src = src.replace('actions.grid(row=6, column=0, sticky="ew", pady=(8, 0))', 'actions.grid(row=2, column=0, sticky="ew", pady=(8, 0))')

    # Bind Enter inside POS
    src = src.replace('self.entry4.pack(fill=X, pady=(4, 6))', 'self.entry4.pack(fill=X, pady=(4, 6))\n        self.entry4.bind("<Return>", lambda e: self.add_to_cart())')
    
    # 4. Auto clear bill
    src = src.replace('messagebox.showinfo("Success", "Bill Saved")', 'messagebox.showinfo("Success", "Bill Saved")\n        self.clear_bill()')

    with open('employee.py', 'w', encoding='utf-8') as f:
        f.write(src)

def refactor_admin():
    with open('admin.py', 'r', encoding='utf-8') as f:
        src = f.read()

    # Login button and zoom
    login_btn_add = """
        act_row = Frame(card, bg=T.CARD)
        act_row.pack(anchor=W, fill=X, pady=(16, 0))
        
        self.btn_back = Button(act_row, text="← Back to Main", command=lambda: exit_to_main() if exit_to_main else None)
        self.btn_back.pack(side=LEFT, ipady=4)
        T.btn_ghost(self.btn_back)
        
        def z_out():
            T.update_zoom(-1)
            T.setup_ttk(top)
            for widget in top.winfo_children(): widget.destroy()
            global page1
            page1 = login_page(top)
            top.bind("<Return>", lambda e: page1.login(e))
        def z_in():
            T.update_zoom(1)
            T.setup_ttk(top)
            for widget in top.winfo_children(): widget.destroy()
            global page1
            page1 = login_page(top)
            top.bind("<Return>", lambda e: page1.login(e))
            
        z2 = Button(act_row, text="+", command=z_in, width=3)
        z2.pack(side=RIGHT, padx=2)
        T.btn_secondary(z2)
        z1 = Button(act_row, text="-", command=z_out, width=3)
        z1.pack(side=RIGHT, padx=2)
        T.btn_secondary(z1)
"""
    src = src.replace('''        self.button1 = Button(card, text="Sign in", command=self.login)
        self.button1.pack(anchor=W, fill=X, ipady=12)
        T.btn_primary(self.button1)''', '''        self.button1 = Button(card, text="Sign in", command=self.login)
        self.button1.pack(anchor=W, fill=X, ipady=12)
        T.btn_primary(self.button1)''' + login_btn_add)
        
    # Unbind <Return> in admin
    src = src.replace('''                global page2
                for widget in root.winfo_children():
                    widget.destroy()''', '''                global page2
                try:
                    root.unbind("<Return>")
                except Exception: pass
                for widget in root.winfo_children():
                    widget.destroy()''')

    with open('admin.py', 'w', encoding='utf-8') as f:
        f.write(src)

if __name__ == '__main__':
    refactor_main()
    refactor_employee()
    refactor_admin()

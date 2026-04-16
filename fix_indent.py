import re

with open('admin.py', 'r', encoding='utf-8') as f:
    text = f.read()

# Fix login() adm
text = text.replace('''                global adm
                global page2
                        for widget in root.winfo_children():
            widget.destroy()
        global adm
        adm = root
                page2 = Admin_Page(adm)''', '''                global page2
                for widget in root.winfo_children():
                    widget.destroy()
                global adm
                adm = root
                page2 = Admin_Page(adm)''')

# Fix inventory() inv
text = text.replace('''def inventory():
    adm.withdraw()
    global inv
    global page3
            for widget in root.winfo_children():
            widget.destroy()
        global inv
        inv = root
    page3 = Inventory(inv)''', '''def inventory():
    global page3
    for widget in root.winfo_children():
        widget.destroy()
    global inv
    inv = root
    page3 = Inventory(inv)''')

# Fix employee() emp
text = text.replace('''def employee():
    adm.withdraw()
    global emp
    global page5
            for widget in root.winfo_children():
            widget.destroy()
        global emp
        emp = root
    page5 = Employee(emp)''', '''def employee():
    global page5
    for widget in root.winfo_children():
        widget.destroy()
    global emp
    emp = root
    page5 = Employee(emp)''')

# Fix invoices() invoice
text = text.replace('''def invoices():
    adm.withdraw()
    global invoice
            for widget in root.winfo_children():
            widget.destroy()
        global invoice
        invoice = root
    page7 = Invoice(invoice)''', '''def invoices():
    for widget in root.winfo_children():
        widget.destroy()
    global invoice
    invoice = root
    page7 = Invoice(invoice)''')

# Fix add_product
text = text.replace('''def add_product(self):
        global p_add
        global page4
                for widget in root.winfo_children():
            widget.destroy()
        global p_add
        p_add = root
        page4 = add_product(p_add)''', '''def add_product(self):
        global page4
        for widget in root.winfo_children():
            widget.destroy()
        global p_add
        p_add = root
        page4 = add_product(p_add)''')

# Fix update_product
text = text.replace('''def update_product(self):
        if len(self.sel)==1:
            global p_update
                    for widget in root.winfo_children():
            widget.destroy()
        global p_update
        p_update = root
            page9 = Update_Product(p_update)''', '''def update_product(self):
        if len(self.sel)==1:
            for widget in root.winfo_children():
                widget.destroy()
            global p_update
            p_update = root
            page9 = Update_Product(p_update)''')

with open('admin.py', 'w', encoding='utf-8') as f:
    f.write(text)

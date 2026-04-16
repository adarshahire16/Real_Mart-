import re

with open("employee.py", "r", encoding="utf-8") as f:
    src = f.read()

# 1. Update Cart class
cart_mod = '''class Cart:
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
        self.items.clear()'''
src = re.sub(r'class Cart:.*?def remove_items\(self\):\n        self\.items\.clear\(\)', cart_mod, src, flags=re.DOTALL)

# 2. Replace Scrolledtext1 initialization
scroll_init = r'''        self.Scrolledtext1 = tkst.ScrolledText\(
            right,
            height=4,
            borderwidth=0,
            font=\("Consolas", 10\),
            bg=T.CARD,
            fg=T.TEXT_ON_LIGHT,
            insertbackground=T.ORANGE,
            selectbackground=T.ORANGE,
            selectforeground=T.WHITE,
            relief=FLAT,
            highlightthickness=1,
            highlightbackground=T.BORDER_SUBTLE,
            highlightcolor=T.ORANGE,
        \)
        self.Scrolledtext1.grid\(row=1, column=0, sticky="nsew", pady=\(0, 8\)\)'''

tree_init = '''        style = ttk.Style()
        style.theme_use("default")
        style.configure("Treeview", background=T.CARD, foreground=T.TEXT_ON_LIGHT, rowheight=28, fieldbackground=T.CARD, borderwidth=0, font=T.FONT_UI_SM)
        style.map("Treeview", background=[("selected", T.ORANGE)])
        style.configure("Treeview.Heading", background=T.CARD_SOFT, foreground=T.TEXT_SUB, font=T.FONT_SECTION)
        
        self.tree = ttk.Treeview(right, columns=("Product", "Qty", "Price"), show="headings", height=8, selectmode="browse")
        self.tree.heading("Product", text="Product Name", anchor=W)
        self.tree.heading("Qty", text="Qty", anchor=W)
        self.tree.heading("Price", text="Price (Rs.)", anchor=W)

        self.tree.column("Product", anchor=W, width=160)
        self.tree.column("Qty", anchor=W, width=60)
        self.tree.column("Price", anchor=W, width=80)
        
        self.tree.grid(row=1, column=0, sticky="nsew", pady=(0, 8))'''
src = re.sub(scroll_init, tree_init, src)

# 3. Replace add_to_cart
add_orig = r'''    def add_to_cart\(self\):
        self\.Scrolledtext1\.configure\(state="normal"\)
        strr = self\.Scrolledtext1\.get\('1\.0', END\)
        if strr\.find\('Total'\)==-1:
            product_name = self.combo3.get\(\)
            if\(product_name!=""\):
                product_qty = self.entry4.get\(\)
                find_mrp = "SELECT mrp, stock FROM raw_inventory WHERE product_name = \?"
                cur\.execute\(find_mrp, \[product_name\]\)
                results = cur\.fetchall\(\)
                stock = results\[0\]\[1\]
                mrp = results\[0\]\[0\]
                if product_qty\.isdigit\(\)==True:
                    req_qty = int\(product_qty\)
                    if req_qty > stock:
                        req_qty = stock
                        if req_qty <= 0:
                            messagebox\.showerror\("Out of Stock", "Product is completely out of stock\.", parent=biller\)
                            return
                        messagebox\.showinfo\("Limit Reached", f"Only \{stock\} available\. Added \{stock\} to cart\.", parent=biller\)
                    
                    sp = mrp \* req_qty
                    item = Item\(product_name, mrp, req_qty\)
                    self\.cart\.add_item\(item\)
                    self\.Scrolledtext1\.configure\(state="normal"\)
                    bill_text = "\{\}\\t\\t\\t\\t\\t\\t\{\}\\t\\t\\t\\t\\t   \{\}\\n"\.format\(product_name, req_qty, sp\)
                    self\.Scrolledtext1\.insert\('insert', bill_text\)
                    self\.Scrolledtext1\.configure\(state="disabled"\)
                else:
                    messagebox\.showerror\("Oops!", "Invalid quantity\.", parent=biller\)
            else:
                messagebox\.showerror\("Oops!", "Choose a product\.", parent=biller\)
        else:
            self\.Scrolledtext1\.delete\('1\.0', END\)
            new_li = \[\]
            li = strr\.split\("\\n"\)
            for i in range\(len\(li\)\):
                if len\(li\[i\]\)!=0:
                    if li\[i\]\.find\('Total'\)==-1:
                        new_li\.append\(li\[i\]\)
                    else:
                        break
            for j in range\(len\(new_li\)-1\):
                self\.Scrolledtext1\.insert\('insert', new_li\[j\]\)
                self\.Scrolledtext1\.insert\('insert','\\n'\)'''

add_new = '''    def add_to_cart(self):
        if self._grand_total > 0:
            self.clear_bill()
            
        product_name = self.combo3.get()
        if product_name != "":
            product_qty = self.entry4.get()
            find_mrp = "SELECT mrp, stock FROM raw_inventory WHERE product_name = ?"
            cur.execute(find_mrp, [product_name])
            results = cur.fetchall()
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
                self.tree.insert("", END, values=(product_name, req_qty, f"{sp:.2f}"))
                self.clear_selection()
            else:
                messagebox.showerror("Oops!", "Invalid quantity.", parent=biller)
        else:
            messagebox.showerror("Oops!", "Choose a product.", parent=biller)'''

src = re.sub(r'    def add_to_cart\(self\):.*?self\.Scrolledtext1\.insert\(\'insert\',\'\\n\'\)', add_new, src, flags=re.DOTALL)


# 4. Replace remove_product
rem_new = '''    def remove_product(self):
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
            
        if self._grand_total > 0:
            self._grand_total = 0
            self._update_change_display()'''

src = re.sub(r'    def remove_product\(self\):.*?self\.Scrolledtext1\.configure\(state="disabled"\)', rem_new, src, flags=re.DOTALL)


# 5. Fix clear_bill
clear_new = '''    def clear_bill(self):
        self.entry1.configure(state="normal")
        self.entry2.configure(state="normal")
        self.entry1.delete(0, END)
        self.entry2.delete(0, END)
        
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        try: self.cart.items.clear()
        except: pass
        self.cart.dictionary.clear()
        self.state = 1
        self._grand_total = 0.0
        self._update_change_display()
        self.clear_selection()'''
        
src = re.sub(r'    def clear_bill\(self\):.*?self\.clear_selection\(\)', clear_new, src, flags=re.DOTALL)


# 6. Replace total_bill
total_new = '''    def total_bill(self):
        if self.cart.isEmpty():
            messagebox.showerror("Oops!", "Add a product.", parent=biller)
        else:
            self._grand_total = self.cart.total()
            self._update_change_display()
            # Just visually acknowledge total
            messagebox.showinfo("Total Generated", f"Grand Total: Rs. {self._grand_total:.2f}\\nProceed to Generate Bill.", parent=biller)
'''
src = re.sub(r'    def total_bill\(self\):.*?self\._update_change_display\(\)\n            else:\n                return', total_new, src, flags=re.DOTALL)


# 7. Fix gen_bill
gen_bill_new = '''                    bill_body = "Product\\t\\t\\tQty\\tPrice\\n"
                    bill_body += "─" * 40 + "\\n"
                    for child in self.tree.get_children():
                        val = self.tree.item(child, 'values')
                        bill_body += f"{val[0]}\\t\\t\\t{val[1]}\\t{val[2]}\\n"
                    
                    foot = [
                        "",
                        "─" * 40,
                        f"Grand Total: Rs. {grand:.2f}",
                        "Payment method: {}".format(payment),
                        "Bill time: {}".format(bill_time_short),
                    ]
                    if payment == "Cash":
                        foot.append("Cash received: Rs. {:.2f}".format(cash_t))
                        foot.append("Change to return: Rs. {:.2f}".format(chg))
                        
                    bill_body += "\\n".join(foot)'''
src = re.sub(r'                    self\.Scrolledtext1\.configure\(state="normal"\).*?bill_body = self\.Scrolledtext1\.get\("1\.0", END\)', gen_bill_new, src, flags=re.DOTALL)


with open("employee.py", "w", encoding="utf-8") as f:
    f.write(src)
print("Updated successfully")

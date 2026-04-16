import re

def patch_employee():
    with open('employee.py', 'r', encoding='utf-8') as f:
        src = f.read()

    # 1. Remove initial root=Tk() and Setup
    src = re.sub(
        r'root\s*=\s*Tk\(\)\n+root\.geometry\(.*?\)\n+root\.title\(.*?\)\n+T\.style_root\(root\)\n+T\.setup_ttk\(root\)',
        'root = None\nbiller = None\nexit_to_main = None',
        src,
        count=1
    )

    # 2. Defer StringVar to init_vars
    vars_to_defer = ['user', 'passwd', 'fname', 'lname', 'new_user', 'new_passwd', 
                     'cust_name', 'cust_num', 'cust_new_bill', 'cust_search_bill', 'bill_date']
    
    global_inits = "\n".join([f"{v} = None" for v in vars_to_defer])
    
    init_func = f"""
{global_inits}

def init_vars(parent):
    global {', '.join(vars_to_defer)}
{chr(10).join(['    ' + v + ' = StringVar(parent)' for v in vars_to_defer])}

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
"""

    for v in vars_to_defer:
        src = re.sub(rf'{v}\s*=\s*StringVar\(\)\n*', '', src)

    src = src.replace('def random_bill_number', init_func + '\n\ndef random_bill_number')

    # 3. Patch login to use root instead of Toplevel
    src = src.replace('biller = Toplevel()', '        for widget in root.winfo_children():\n            widget.destroy()\n        global biller\n        biller = root')

    # 4. Patch login window destructions / protocols
    src = src.replace('biller.protocol("WM_DELETE_WINDOW", exitt)', '')
    src = src.replace('biller.mainloop()', '')

    # 5. Patch logout to go back to login_page instead of just root.deiconify()
    logout_replacement = """    if sure == True:
        for widget in root.winfo_children():
            widget.destroy()
        global page1
        page1 = login_page(root)
        root.bind("<Return>", login)"""
    src = re.sub(r'    if sure == True:\n        biller\.destroy\(\)\n        root\.deiconify\(\)\n        page1\.entry1\.delete\(0, END\)\n        page1\.entry2\.delete\(0, END\)', logout_replacement, src)

    # 6. Patch exitt to return to main menu
    exitt_replacement = """    sure = messagebox.askyesno("Exit","Are you sure you want to exit to main menu?", parent=biller)
    if sure == True:
        root.unbind("<Return>")
        if exit_to_main:
            exit_to_main()"""
    src = re.sub(r'    sure = messagebox.askyesno\("Exit","Are you sure you want to exit\?", parent=biller\)\n    if sure == True:\n        biller\.destroy\(\)\n        root\.destroy\(\)', exitt_replacement, src)

    # 7. Remove automatic execution at bottom
    src = re.sub(r'page1 = login_page\(root\)\nroot\.bind\("<Return>", login\)\nroot\.mainloop\(\)', '', src)

    with open('employee.py', 'w', encoding='utf-8') as f:
        f.write(src)

def patch_admin():
    with open('admin.py', 'r', encoding='utf-8') as f:
        src = f.read()

    src = re.sub(
        r'root\s*=\s*Tk\(\)\n+root\.geometry\(.*?\)\n+root\.title\(.*?\)\n+root\.minsize\(.*?\)\n+T\.style_root\(root\)\n+T\.setup_ttk\(root\)',
        'root = None\nadm = None\ninv = None\np_update = None\np_add = None\ninvoice = None\nemp = None\nexit_to_main = None',
        src,
        count=1
    )

    vars_to_defer = ['user', 'passwd', 'fname', 'lname']
    global_inits = "\n".join([f"{v} = None" for v in vars_to_defer])
    
    init_func = f"""
{global_inits}

def init_vars(parent):
    global {', '.join(vars_to_defer)}
{chr(10).join(['    ' + v + ' = StringVar(parent)' for v in vars_to_defer])}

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
"""

    for v in vars_to_defer:
        src = re.sub(rf'{v}\s*=\s*StringVar\(\)\n*', '', src)

    src = src.replace('def random_emp_id', init_func + '\n\ndef random_emp_id')

    def toplevel_to_frame(source, global_name):
        return source.replace(f'{global_name} = Toplevel()', f'        for widget in root.winfo_children():\n            widget.destroy()\n        global {global_name}\n        {global_name} = root')
    
    src = toplevel_to_frame(src, 'adm')
    src = src.replace('adm.protocol("WM_DELETE_WINDOW", exitt)', '')
    src = src.replace('adm.mainloop()', '')

    src = toplevel_to_frame(src, 'inv')
    src = src.replace('inv.protocol("WM_DELETE_WINDOW", exitt)', '')
    src = src.replace('inv.mainloop()', '')

    src = toplevel_to_frame(src, 'emp')
    src = src.replace('emp.protocol("WM_DELETE_WINDOW", exitt)', '')
    src = src.replace('emp.mainloop()', '')

    src = toplevel_to_frame(src, 'invoice')
    src = src.replace('invoice.protocol("WM_DELETE_WINDOW", exitt)', '')
    src = src.replace('invoice.mainloop()', '')

    src = toplevel_to_frame(src, 'p_add')
    src = src.replace('p_add.mainloop()', '')

    src = toplevel_to_frame(src, 'p_update')
    src = src.replace('p_update.protocol("WM_DELETE_WINDOW", self.ex2)', '')
    src = src.replace('p_update.mainloop()', '')

    src = src.replace('root.withdraw()', '')
    
    exitt_replacement = """def exitt():
    sure = messagebox.askyesno("Exit","Are you sure you want to exit to main menu?", parent=root)
    if sure == True:
        try:
            root.unbind("<Return>")
        except Exception:
            pass
        if exit_to_main:
            exit_to_main()"""
    src = re.sub(r'def exitt\(\):\n    sure = messagebox\.askyesno\("Exit","Are you sure you want to exit\?", parent=root\)\n    if sure == True:\n        adm\.destroy\(\)\n        root\.destroy\(\)', exitt_replacement, src)

    logout_replacement = """    def Logout(self):
        sure = messagebox.askyesno("Logout", "Are you sure you want to logout?", parent=adm)
        if sure == True:
            for widget in root.winfo_children():
                widget.destroy()
            global page1
            page1 = login_page(root)
            root.bind("<Return>", lambda e: page1.login(e))"""
    src = re.sub(r'    def Logout\(self\):\n        sure = messagebox\.askyesno\("Logout", "Are you sure you want to logout\?", parent=adm\)\n        if sure == True:\n            adm\.destroy\(\)\n            root\.deiconify\(\)\n            page1\.entry1\.delete\(0, END\)\n            page1\.entry2\.delete\(0, END\)', logout_replacement, src)

    inv_exit_repl = """    def Exit(self):
        sure = messagebox.askyesno("Exit","Are you sure you want to return to Admin panel?", parent=inv)
        if sure == True:
            for widget in root.winfo_children():
                widget.destroy()
            global page2
            page2 = Admin_Page(root)"""
    src = re.sub(r'    def Exit\(self\):\n        sure = messagebox\.askyesno\("Exit","Are you sure you want to exit\?", parent=inv\)\n        if sure == True:\n            inv\.destroy\(\)\n            adm\.deiconify\(\)', inv_exit_repl, src)

    inv_logout_repl = """    def Logout(self):
        sure = messagebox.askyesno("Logout", "Are you sure you want to logout?", parent=inv)
        if sure == True:
            for widget in root.winfo_children():
                widget.destroy()
            global page1
            page1 = login_page(root)
            root.bind("<Return>", lambda e: page1.login(e))"""
    src = re.sub(r'    def Logout\(self\):\n        sure = messagebox\.askyesno\("Logout", "Are you sure you want to logout\?", parent=inv\)\n        if sure == True:\n            inv\.destroy\(\)\n            adm\.destroy\(\)\n            root\.deiconify\(\)\n            page1\.entry1\.delete\(0, END\)\n            page1\.entry2\.delete\(0, END\)', inv_logout_repl, src)

    ex2_repl = """    def ex2(self):
        sure = messagebox.askyesno("Exit","Are you sure you want to return to inventory?", parent=p_update)
        if sure == True:
            for widget in root.winfo_children():
                widget.destroy()
            global page3
            page3 = Inventory(root)
            page3.DisplayData()"""
    src = re.sub(r'    def ex2\(self\):\n        sure = messagebox\.askyesno\("Exit","Are you sure you want to exit\?", parent=p_update\)\n        if sure == True:\n            p_update\.destroy\(\)\n            inv\.deiconify\(\)', ex2_repl, src)

    emp_exit_repl = """    def Exit(self):
        sure = messagebox.askyesno("Exit","Are you sure you want to return to Admin panel?", parent=emp)
        if sure == True:
            for widget in root.winfo_children():
                widget.destroy()
            global page2
            page2 = Admin_Page(root)"""
    src = re.sub(r'    def Exit\(self\):\n        sure = messagebox\.askyesno\("Exit","Are you sure you want to exit\?", parent=emp\)\n        if sure == True:\n            emp\.destroy\(\)\n            adm\.deiconify\(\)', emp_exit_repl, src)

    invoice_exit_repl = """    def Exit(self):
        sure = messagebox.askyesno("Exit","Are you sure you want to return to Admin panel?", parent=invoice)
        if sure == True:
            for widget in root.winfo_children():
                widget.destroy()
            global page2
            page2 = Admin_Page(root)"""
    src = re.sub(r'    def Exit\(self\):\n        sure = messagebox\.askyesno\("Exit","Are you sure you want to exit\?", parent=invoice\)\n        if sure == True:\n            invoice\.destroy\(\)\n            adm\.deiconify\(\)', invoice_exit_repl, src)

    padd_close_repl = """                                        for widget in root.winfo_children():
                                            widget.destroy()
                                        global page3
                                        page3 = Inventory(root)
                                        page3.DisplayData()"""
    src = re.sub(r'                                        page3\.tree\.delete\(\*page3\.tree\.get_children\(\)\)\n                                        page3\.DisplayData\(\)\n                                        p_add\.destroy\(\)', padd_close_repl, src)

    src = re.sub(r'page1 = login_page\(root\)\nroot\.bind\("<Return>", lambda e: page1\.login\(e\)\)\nroot\.mainloop\(\)', '', src)
    
    with open('admin.py', 'w', encoding='utf-8') as f:
        f.write(src)

def patch_main():
    with open('main.py', 'r', encoding='utf-8') as f:
        src = f.read()

    src = re.sub(r'def _run_module.*?except OSError as e:.*?parent=main,\n        \)\n+', '', src, flags=re.DOTALL)
    
    repl_emp_adm = """import employee
import admin

def render_main_menu():
    for widget in main.winfo_children():
        widget.destroy()
    build_main_menu(main)

def emp():
    employee.start_staff_pos(main, render_main_menu)

def adm():
    admin.start_admin_hub(main, render_main_menu)
"""
    src = re.sub(r'def emp\(\):\n    main\.withdraw\(\)\n    _run_module\("employee\.py"\)\n    main\.deiconify\(\)\n\n\ndef adm\(\):\n    main\.withdraw\(\)\n    _run_module\("admin\.py"\)\n    main\.deiconify\(\)', repl_emp_adm, src)

    layout_str = src[src.find('# —— Layout ——'):src.find('main.mainloop()')]
    indent_layout = "    " + layout_str.replace('\n', '\n    ')
    
    top = src[:src.find('# —— Layout ——')]
    bot = src[src.find('main.mainloop()'):]
    
    new_src = top + "def build_main_menu(main):\n" + indent_layout + "\nrender_main_menu()\n" + bot
    
    with open('main.py', 'w', encoding='utf-8') as f:
        f.write(new_src)

if __name__ == '__main__':
    patch_employee()
    patch_admin()
    patch_main()

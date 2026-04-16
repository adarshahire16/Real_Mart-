import traceback
import employee
import theme as T
import tkinter as tk

root = tk.Tk()
T.check_tkinter_or_exit()

employee.init_vars(root)
employee.user.set("ADMIN")
employee.passwd.set("1234")
employee.username = "ADMIN"
employee.biller = root

try:
    employee.bill_window(root)
    print("Success loading bill_window!")
except Exception as e:
    with open("trace.log", "w", encoding="utf-8") as f:
        f.write(traceback.format_exc())
    print("Error saved to trace.log")

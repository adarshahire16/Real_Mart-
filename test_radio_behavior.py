import tkinter as tk

def on_click():
    global count
    count += 1
    print(f"Clicked! Count: {count}")

root = tk.Tk()
count = 0
var = tk.StringVar(value="UPI")

rb = tk.Radiobutton(root, text="UPI / QR", variable=var, value="UPI", command=on_click)
rb.pack(pady=20)

root.after(5000, root.destroy) # Auto close
root.mainloop()

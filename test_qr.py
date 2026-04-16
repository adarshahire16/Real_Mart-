import tkinter as tk
import os

top = tk.Tk()
c = tk.Canvas(top, width=200, height=200)
c.pack()

qrs_dir = os.path.join("images", "qrs")
qr_list = [os.path.join(qrs_dir, f) for f in os.listdir(qrs_dir) if f.lower().endswith(('.png', '.jpg', '.jpeg', '.bmp'))]
qr_path = qr_list[0] if qr_list else None

print(f"Testing with: {qr_path}")

if qr_path and os.path.exists(qr_path):
    try:
        from PIL import Image, ImageTk
        img = Image.open(qr_path).convert("RGB").resize((200, 200), Image.Resampling.LANCZOS)
        qr_photo = ImageTk.PhotoImage(img)
        c.create_image(100, 100, image=qr_photo, anchor=tk.CENTER)
        c.configure(width=200, height=200)
        print(f"Loaded successfully: {qr_path}")
    except Exception as e:
        print(f"PIL Image Loading Error: {e}")
        try:
            qr_photo = tk.PhotoImage(file=qr_path)
            c.create_image(0, 0, image=qr_photo, anchor=tk.NW)
            c.configure(width=200, height=200)
            print(f"Loaded successfully via PhotoImage: {qr_path}")
        except Exception as e2:
            print(f"PhotoImage Loading Error: {e2}")
            pass
            
top.update()
print("Done testing.")

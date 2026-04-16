import qrcode
from PIL import Image

def test_qr():
    upi_id = "test@upi"
    amount = "123.45"
    note = "Bill_TEST001"
    upi_uri = f"upi://pay?pa={upi_id}&pn=RealMart&am={amount}&cu=INR&tn={note}"
    
    print(f"Testing URI: {upi_uri}")
    
    qr = qrcode.QRCode(version=1, box_size=10, border=2)
    qr.add_data(upi_uri)
    qr.make(fit=True)
    qr_img = qr.make_image(fill_color="black", back_color="white")
    
    print(f"QR Image size: {qr_img.size}")
    qr_img.save("test_generated_qr.png")
    print("Test QR saved to test_generated_qr.png")

if __name__ == "__main__":
    test_qr()

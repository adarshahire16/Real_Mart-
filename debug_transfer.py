import urllib.request
import os

def test_transfer():
    with open("test.txt", "w") as f:
        f.write("Hello World from POS")
        
    try:
        with open("test.txt", "rb") as f:
            data = f.read()
            
        url = "https://transfer.sh/test_bill.txt"
        req = urllib.request.Request(url, data=data, method="PUT")
        req.add_header("User-Agent", "Mozilla/5.0")
        
        print(f"Uploading to {url}...")
        with urllib.request.urlopen(req, timeout=15) as response:
            link = response.read().decode("utf-8").strip()
            print(f"SUCCESS! Link: {link}")
    except Exception as e:
        print(f"TRANSFER FAILED: {e}")
    finally:
        if os.path.exists("test.txt"):
            os.remove("test.txt")

if __name__ == "__main__":
    test_transfer()

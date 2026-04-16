import urllib.request
import urllib.parse
import os

def test_catbox():
    with open("test.txt", "w") as f:
        f.write("Hello Catbox")
        
    url = "https://catbox.moe/user/api.php"
    boundary = "----WebKitFormBoundary7MA4YWxkTrZu0gW"
    
    try:
        with open("test.txt", "rb") as f:
            data = f.read()
            
        parts = [
            f"--{boundary}",
            'Content-Disposition: form-data; name="reqtype"',
            "",
            "fileupload",
            f"--{boundary}",
            'Content-Disposition: form-data; name="fileToUpload"; filename="test.txt"',
            "Content-Type: text/plain",
            "",
            data,
            f"--{boundary}--",
            ""
        ]
        
        body = b""
        for part in parts:
            if isinstance(part, str):
                body += part.encode("utf-8") + b"\r\n"
            else:
                body += part + b"\r\n"
                
        req = urllib.request.Request(url, data=body)
        req.add_header("Content-Type", f"multipart/form-data; boundary={boundary}")
        req.add_header("User-Agent", "Mozilla/5.0")
        
        print(f"Uploading to {url}...")
        with urllib.request.urlopen(req, timeout=15) as response:
            link = response.read().decode("utf-8").strip()
            print(f"SUCCESS! Link: {link}")
    except Exception as e:
        print(f"CATBOX FAILED: {e}")
    finally:
        if os.path.exists("test.txt"):
            os.remove("test.txt")

if __name__ == "__main__":
    test_catbox()

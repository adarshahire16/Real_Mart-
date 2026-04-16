import urllib.request
import json
import os

def test_upload():
    # Create a dummy file
    with open("test.txt", "w") as f:
        f.write("Hello World")
        
    url = "https://file.io"
    boundary = "----WebKitFormBoundary7MA4YWxkTrZu0gW"
    
    try:
        with open("test.txt", "rb") as f:
            file_content = f.read()
            
        parts = [
            f"--{boundary}",
            'Content-Disposition: form-data; name="file"; filename="test.txt"',
            "Content-Type: text/plain",
            "",
            file_content,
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
        req.add_header("User-Agent", "Mozilla/5.0") # Some APIs block python-urllib
        
        print(f"Sending request to {url}...")
        with urllib.request.urlopen(req, timeout=10) as response:
            print(f"Response Status: {response.getcode()}")
            res_data = json.loads(response.read().decode("utf-8"))
            print(f"Response Body: {res_data}")
    except Exception as e:
        print(f"UPLOAD FAILED: {e}")
        import traceback
        traceback.print_exc()
    finally:
        if os.path.exists("test.txt"):
            os.remove("test.txt")

if __name__ == "__main__":
    test_upload()

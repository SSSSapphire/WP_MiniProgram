import io
import json
import os
import urllib.request
import zipfile

meta = json.load(urllib.request.urlopen("https://pypi.org/pypi/qrcode/json", timeout=30))
urls = [u["url"] for u in meta["urls"] if u["filename"].endswith(".whl")]
print(urls[0])
data = urllib.request.urlopen(urls[0], timeout=30).read()
os.makedirs(".vendor", exist_ok=True)
zipfile.ZipFile(io.BytesIO(data)).extractall(".vendor")
print("qrcode wheel extracted")

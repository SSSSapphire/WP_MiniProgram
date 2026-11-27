import json
import re
from pathlib import Path

root = Path("miniprogram")
errors = []

app = json.loads((root / "app.json").read_text(encoding="utf-8"))
for page in app["pages"]:
    for ext in ("js", "json", "wxml", "wxss"):
        path = root / f"{page}.{ext}"
        if not path.exists():
            errors.append(f"missing page file: {path}")

for item in app["tabBar"]["list"]:
    for key in ("iconPath", "selectedIconPath"):
        path = root / item[key]
        if not path.exists():
            errors.append(f"missing tab icon: {path}")

texts = []
for pattern in ("**/*.js", "**/*.wxml", "**/*.json"):
    for path in root.glob(pattern):
        texts.append((path, path.read_text(encoding="utf-8")))

for path, text in texts:
    for match in re.findall(r"['\"](/assets/[^'\"]+)['\"]", text):
        target = root / match.lstrip("/")
        if not target.exists():
            errors.append(f"{path}: missing asset {match}")

# CSS brace balance and empty rules
for path in root.glob("**/*.wxss"):
    text = path.read_text(encoding="utf-8")
    if text.count("{") != text.count("}"):
        errors.append(f"{path}: unbalanced braces {text.count('{')} / {text.count('}')}")

# WXML structural checks: unmatched moustaches
for path in root.glob("**/*.wxml"):
    text = path.read_text(encoding="utf-8")
    if text.count("{{") != text.count("}}"):
        errors.append(f"{path}: unbalanced moustaches")
    if re.search(r"\{\{[^}]*<[^}]*\}\}", text):
        errors.append(f"{path}: raw < in moustache")

if errors:
    for error in errors:
        print("ERROR", error)
    raise SystemExit(1)
print("structure/assets/css checks ok")

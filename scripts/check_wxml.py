from lxml import etree
from pathlib import Path
import re

errors = []
for path in Path("miniprogram").rglob("*.wxml"):
    source = path.read_text(encoding="utf-8")
    # XML comments are fine; make wx: prefix parseable, and protect templating braces.
    source = source.replace("wx:", "wx_")
    source = re.sub(r"\bwx_else\b(?=\s|>)", 'wx_else="true"', source)
    source = re.sub(r"\{\{.*?\}\}", "MUSTACHE", source, flags=re.S)
    try:
        etree.fromstring(source.encode("utf-8"))
    except etree.XMLSyntaxError as exc:
        errors.append((str(path), str(exc)))
if errors:
    for path, err in errors:
        print("FAIL", path, err)
    raise SystemExit(1)
print("wxml xml-structure ok")

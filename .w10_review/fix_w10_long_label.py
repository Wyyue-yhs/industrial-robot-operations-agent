from pathlib import Path

path = Path(__file__).with_name("generate_w10.py")
text = path.read_text(encoding="utf-8")
old = '"not evidence.siemens_product_runtime_verified", "external_application_verified", "PARTIAL_P"'
new = '"not evidence.siemens_product_runtime_verified", "application_receipt", "PARTIAL_P"'
if text.count(old) != 1:
    raise RuntimeError(f"match count={text.count(old)}")
path.write_text(text.replace(old, new, 1), encoding="utf-8", newline="\n")
print("fixed long SVG label")

"""Crea dist/lambda.zip con app.py en la raíz (reproducible: mismo código, mismo hash)."""
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

root = Path(__file__).resolve().parents[1]
out = root / "dist" / "lambda.zip"
out.parent.mkdir(exist_ok=True)

info = ZipInfo("app.py", date_time=(2020, 1, 1, 0, 0, 0))
info.compress_type = ZIP_DEFLATED
info.external_attr = 0o644 << 16
source = (root / "lambda" / "app.py").read_bytes().replace(b"\r\n", b"\n")
with ZipFile(out, "w") as zf:
    zf.writestr(info, source)
print(out)

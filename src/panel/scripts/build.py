"""Buduje www/index.html.gz z www/index.src.html (panel Yi-cam, PL)."""
import gzip, re, pathlib

root = pathlib.Path(__file__).resolve().parent.parent
src = (root / "www" / "index.src.html").read_text(encoding="utf8")
out = root / "dist"
out.mkdir(exist_ok=True)
(out / "index.html").write_text(src, encoding="utf8")
with gzip.GzipFile(out / "index.html.gz", "wb", 9, mtime=0) as f:
    f.write(src.encode("utf8"))
js = re.search(r"<script>(.*)</script>", src, re.S).group(1)
(out / "check.js").write_text(js, encoding="utf8")  # node --check dist/check.js
print("html", len(src), "gz", (out / "index.html.gz").stat().st_size)

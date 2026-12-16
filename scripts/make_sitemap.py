"""docs/ 以下の index.html から docs/sitemap.xml を作る（GitHub Pages 用）。
道具を足したら `python3 scripts/make_sitemap.py` を流す。push 時は IndexNow ワークフローも自動で作り直す。"""
import pathlib, subprocess, datetime

BASE = "https://us-account.github.io/office-tools-jp/"
root = pathlib.Path(__file__).resolve().parent.parent
docs = root / "docs"

def lastmod(p):
    out = subprocess.run(["git", "log", "-1", "--format=%cs", "--", str(p)],
                         cwd=root, capture_output=True, text=True).stdout.strip()
    return out or datetime.date.today().isoformat()

urls = []
for p in sorted(docs.rglob("index.html")):
    if 'http-equiv="refresh"' in p.read_text(encoding="utf-8"):  # 転送だけのページ（products/）は載せない
        continue
    rel = p.parent.relative_to(docs).as_posix()
    loc = BASE if rel == "." else BASE + rel + "/"
    urls.append(f"  <url><loc>{loc}</loc><lastmod>{lastmod(p)}</lastmod></url>")

xml = ('<?xml version="1.0" encoding="UTF-8"?>\n'
       '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
       + "\n".join(urls) + "\n</urlset>\n")
(docs / "sitemap.xml").write_text(xml, encoding="utf-8")
print(f"{len(urls)} urls")

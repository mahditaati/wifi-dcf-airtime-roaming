"""Build report/report.pdf from report/report.md.

Markdown -> HTML with mistune (tables + $...$ math), math rendered by KaTeX in the browser,
then printed to PDF by headless Google Chrome. Run from anywhere:
    python3 report/build_pdf.py
"""
import os
import re
import subprocess
import sys

import mistune

HERE = os.path.dirname(os.path.abspath(__file__))
SRC, HTML, PDF = (os.path.join(HERE, f) for f in ("report.md", "report.html", "report.pdf"))
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
KATEX = "https://cdn.jsdelivr.net/npm/katex@0.16.11/dist"

CSS = """
@page { size: A4; margin: 16mm 14mm; }
body { font-family: -apple-system, "Helvetica Neue", Arial, sans-serif; font-size: 10.5pt; line-height: 1.45; color: #111; }
h1 { font-size: 20pt; } h2 { font-size: 15pt; border-bottom: 1px solid #999; padding-bottom: 2px; margin-top: 1.6em; }
h3 { font-size: 12.5pt; margin-top: 1.3em; } h2, h3 { break-after: avoid; }
table { border-collapse: collapse; margin: 0.6em 0; font-size: 9pt; width: 100%; }
th, td { border: 1px solid #aaa; padding: 3px 5px; vertical-align: top; }
th { background: #eee; } tr { break-inside: avoid; }
img { max-width: 100%; max-height: 120mm; display: block; margin: 0.5em auto; break-inside: avoid; }
code { font-family: Menlo, monospace; font-size: 9pt; background: #f3f3f3; padding: 0 2px; }
pre { background: #f3f3f3; padding: 6px; font-size: 8.5pt; white-space: pre-wrap; }
blockquote { margin: 0.5em 0; padding-left: 10px; border-left: 3px solid #bbb; color: #333; }
.katex { font-size: 1.0em; }
"""


def main():
    md = mistune.create_markdown(plugins=["table", "math", "strikethrough"], escape=False)
    with open(SRC, encoding="utf-8") as f:
        text = f.read()
    # a "|" inside $...$ (absolute value) would split a table cell: write it as \vert for rendering only
    text = re.sub(r"\$[^$\n]+\$", lambda m: m.group(0).replace("|", r"\vert "), text)
    body = md(text)
    html = f"""<!doctype html><html><head><meta charset="utf-8"><title>CA2 report</title>
<link rel="stylesheet" href="{KATEX}/katex.min.css">
<script src="{KATEX}/katex.min.js"></script>
<script src="{KATEX}/contrib/auto-render.min.js"></script>
<style>{CSS}</style></head><body>
{body}
<script>renderMathInElement(document.body, {{delimiters: [
  {{left: "$$", right: "$$", display: true}}, {{left: "\\\\[", right: "\\\\]", display: true}},
  {{left: "\\\\(", right: "\\\\)", display: false}}, {{left: "$", right: "$", display: false}}],
  throwOnError: false}});</script>
</body></html>"""
    with open(HTML, "w", encoding="utf-8") as f:
        f.write(html)
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--allow-file-access-from-files",
                    "--virtual-time-budget=15000", "--no-pdf-header-footer",
                    f"--print-to-pdf={PDF}", "file://" + HTML], check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print("wrote", PDF)


if __name__ == "__main__":
    sys.exit(main())

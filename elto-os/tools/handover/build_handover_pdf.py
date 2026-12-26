#!/usr/bin/env python3
"""
Build the ElTo OS handover PDF from the handover Markdown.

Usage:
    python3 tools/handover/build_handover_pdf.py [INPUT_MD] [OUTPUT_PDF]

Defaults:
    INPUT_MD   = docs/ELTO-HANDOVER.md   (relative to repo root)
    OUTPUT_PDF = docs/ELTO-HANDOVER.pdf

Requirements:
    pip install markdown weasyprint
    (weasyprint needs system cairo/pango - see README.md)

The fonts/ directory next to this script must stay with it; the PDF
embeds Noto Naskh Arabic, Noto Kufi Arabic and Noto Emoji from there,
so the output looks identical on any machine.
"""
import sys
from pathlib import Path

import markdown
import weasyprint

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent.parent

input_md = Path(sys.argv[1]) if len(sys.argv) > 1 else REPO_ROOT / "docs" / "ELTO-HANDOVER.md"
output_pdf = Path(sys.argv[2]) if len(sys.argv) > 2 else REPO_ROOT / "docs" / "ELTO-HANDOVER.pdf"

md_text = input_md.read_text(encoding="utf-8")
body = markdown.markdown(
    md_text,
    extensions=["tables", "sane_lists"],
)

# Give each block an explicit base direction (WeasyPrint ignores dir="auto"):
# Arabic paragraphs stay RTL; fully-English passages (design briefs, specs)
# read LTR with left-aligned bullets. Direction is decided by the first
# strong-directional character in the block's text.
import re
import unicodedata

TAG_RE = re.compile(r"<[^>]+>")

def _first_strong_direction(html_fragment):
    text = TAG_RE.sub("", html_fragment)
    rtl = ltr = 0
    for ch in text:
        bidi = unicodedata.bidirectional(ch)
        if bidi in ("R", "AL"):
            rtl += 1
        elif bidi == "L":
            ltr += 1
    # Majority of strong letters wins; a block that merely starts with a
    # Latin word but is mostly Arabic stays RTL.
    return "ltr" if ltr > rtl * 2 else "rtl"

BLOCK_RE = re.compile(
    r"<(p|li|h1|h2|h3|h4|blockquote|td|th)(\s[^>]*)?>(.*?)</\1>",
    re.DOTALL,
)

def _set_dir(m):
    tag, attrs, inner = m.group(1), m.group(2) or "", m.group(3)
    direction = _first_strong_direction(inner)
    return f'<{tag} dir="{direction}"{attrs}>{inner}</{tag}>'

body = BLOCK_RE.sub(_set_dir, body)

# Lists whose items are all LTR get LTR alignment so bullets sit on the left.
LIST_RE = re.compile(r"<(ul|ol)(\s[^>]*)?>(.*?)</\1>", re.DOTALL)

def _set_list_dir(m):
    tag, attrs, inner = m.group(1), m.group(2) or "", m.group(3)
    if 'dir="ltr"' in inner and 'dir="rtl"' not in inner:
        return f'<{tag} dir="ltr"{attrs}>{inner}</{tag}>'
    return m.group(0)

body = LIST_RE.sub(_set_list_dir, body)

CSS = """
@font-face { font-family: 'Noto Naskh Arabic'; src: url('FONTS/NotoNaskhArabic-Regular.ttf'); font-weight: normal; }
@font-face { font-family: 'Noto Naskh Arabic'; src: url('FONTS/NotoNaskhArabic-Bold.ttf'); font-weight: bold; }
@font-face { font-family: 'Noto Kufi Arabic'; src: url('FONTS/NotoKufiArabic-Regular.ttf'); font-weight: normal; }
@font-face { font-family: 'Noto Kufi Arabic'; src: url('FONTS/NotoKufiArabic-Bold.ttf'); font-weight: bold; }
@font-face { font-family: 'Noto Emoji'; src: url('FONTS/NotoEmoji.ttf'); }

@page {
  size: A4;
  margin: 18mm 16mm 20mm 16mm;
  @bottom-center {
    direction: ltr; unicode-bidi: isolate;
    content: counter(page) " / " counter(pages);
    font-family: 'Noto Kufi Arabic', 'Noto Emoji', sans-serif;
    font-size: 8pt;
    color: #888;
  }
}

html { direction: rtl; }
body {
  font-family: 'Noto Naskh Arabic', 'Noto Emoji', serif;
  font-size: 11pt;
  line-height: 1.75;
  color: #1a1a1a;
}
h1, h2, h3, h4 {
  font-family: 'Noto Kufi Arabic', 'Noto Emoji', sans-serif;
  line-height: 1.4;
  color: #0f3d3e;
}
h1 { font-size: 20pt; border-bottom: 2px solid #0f3d3e; padding-bottom: 6px; }
h2 { font-size: 15pt; margin-top: 1.4em; border-bottom: 1px solid #bcd; padding-bottom: 4px; page-break-after: avoid; }
h3 { font-size: 12.5pt; margin-top: 1.2em; page-break-after: avoid; }
h4 { font-size: 11.5pt; page-break-after: avoid; }
p { margin: 0.45em 0; }
blockquote {
  margin: 0.6em 0;
  padding: 0.4em 1em;
  border-right: 3px solid #0f3d3e;
  background: #f4f8f8;
  color: #333;
}
code {
  font-family: 'DejaVu Sans Mono', monospace;
  font-size: 9.5pt;
  background: #f0f0f0;
  padding: 1px 4px;
  border-radius: 3px;
  direction: ltr;
  unicode-bidi: embed;
}
pre {
  background: #f6f6f6;
  border: 1px solid #ddd;
  border-radius: 4px;
  padding: 8px 10px;
  direction: ltr;
  text-align: left;
  white-space: pre-wrap;
  page-break-inside: avoid;
}
table {
  border-collapse: collapse;
  width: 100%;
  margin: 0.8em 0;
  font-size: 10pt;
}
th, td {
  border: 1px solid #c9d6d6;
  padding: 4px 8px;
  vertical-align: top;
}
th {
  font-family: 'Noto Kufi Arabic', 'Noto Emoji', sans-serif;
  background: #eef4f4;
}
tr { page-break-inside: avoid; }
ul, ol { margin: 0.4em 0; padding-inline-start: 1.6em; }
li { margin: 0.15em 0; }
hr { border: none; border-top: 1px solid #ccc; margin: 1.2em 0; }
a { color: #0f5a5e; text-decoration: none; }
/* Latin runs inside Arabic text stay left-to-right */
code, pre, a { unicode-bidi: embed; }
""".replace("FONTS", (SCRIPT_DIR / "fonts").as_uri())

html = f"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head><meta charset="utf-8"><style>{CSS}</style></head>
<body>
{body}
</body>
</html>
"""

output_pdf.parent.mkdir(parents=True, exist_ok=True)
weasyprint.HTML(string=html, base_url=str(SCRIPT_DIR)).write_pdf(str(output_pdf))
print(f"PDF written: {output_pdf}")

# Handover PDF build tool

Rebuilds `docs/ELTO-HANDOVER.pdf` from `docs/ELTO-HANDOVER.md` with correct
Arabic RTL rendering, embedded fonts and page numbers.

## Setup

Python 3.10+ required.

```sh
pip install markdown weasyprint
```

WeasyPrint needs Pango/Cairo system libraries:

- Arch: `sudo pacman -S pango cairo` (or `sudo pacman -S python-weasyprint` and skip the pip line for weasyprint)
- Debian/Ubuntu: `sudo apt install libpango-1.0-0 libpangocairo-1.0-0`

No font installation needed: the `fonts/` directory next to the script is
embedded into the PDF (Noto Naskh Arabic, Noto Kufi Arabic, Noto Emoji OFL-licensed).

## Build

From the repo root:

```sh
python3 tools/handover/build_handover_pdf.py
```

Reads `docs/ELTO-HANDOVER.md`, writes `docs/ELTO-HANDOVER.pdf`.
Custom paths: `python3 tools/handover/build_handover_pdf.py INPUT.md OUTPUT.pdf`

## Notes

- Do NOT use wkhtmltopdf for this document: its unpatched Qt garbles Arabic
  bidi text. WeasyPrint renders Arabic RTL correctly.
- Block direction is automatic: paragraphs that are mostly Arabic render
  right-to-left, mostly-English passages (design briefs, specs) render
  left-to-right.
- After updating the .md (new achievements, new decisions), rerun the build
  and commit both files together.

---

# أداة بناء ملف التسليم PDF

تعيد توليد `docs/ELTO-HANDOVER.pdf` من ملف الماركداون مع دعم صحيح للعربية RTL
وخطوط مضمّنة وأرقام صفحات.

## التثبيت

```sh
pip install markdown weasyprint
```

ويحتاج WeasyPrint مكتبات النظام: على Arch ‏`sudo pacman -S pango cairo`‏،
وعلى Debian/Ubuntu ‏`sudo apt install libpango-1.0-0 libpangocairo-1.0-0`.
الخطوط موجودة في مجلد `fonts/` بجانب السكربت وتُضمَّن في الـPDF تلقائيًا.

## البناء

من جذر المستودع:

```sh
python3 tools/handover/build_handover_pdf.py
```

يقرأ `docs/ELTO-HANDOVER.md` ويكتب `docs/ELTO-HANDOVER.pdf`.

## ملاحظات

- لا تستخدم wkhtmltopdf: يشوّه اتجاه النص العربي. WeasyPrint يعرض العربية بشكل سليم.
- اتجاه كل فقرة يُحدَّد تلقائيًا: الفقرات العربية من اليمين لليسار، والمقاطع
  الإنجليزية من اليسار لليمين.
- بعد أي تحديث لملف الماركداون (إنجازات أو قرارات جديدة) أعد البناء واعمل
  commit للملفين معًا.

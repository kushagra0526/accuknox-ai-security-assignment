"""Build response.pdf from response.md: inline the code files, render HTML, print with headless Edge.
Run: python build_pdf.py
"""
import re
import subprocess
from pathlib import Path

import markdown

HERE = Path(__file__).parent
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

CSS = """
@page { size: A4; margin: 15mm; }
body { font-family: Calibri, Arial, sans-serif; font-size: 11pt; line-height: 1.35; color: #000; margin: 0; }
h1 { font-size: 17pt; margin: 0 0 2px; }
h1 + p { margin-top: 0; }
h2 { font-size: 14pt; margin: 18px 0 6px; break-after: avoid; }
h3 { font-size: 12pt; margin: 14px 0 4px; break-after: avoid; }
h4 { font-size: 11pt; margin: 10px 0 2px; break-after: avoid; }
p { margin: 0 0 7px; }
ul, ol { margin: 0 0 7px; padding-left: 20px; }
p, li { orphans: 3; widows: 3; }
a { color: #000; }
code { font-family: Consolas, "Courier New", monospace; font-size: 9.5pt; }
pre { font-size: 8.8pt; line-height: 1.3; margin: 4px 0 9px; white-space: pre-wrap; }
table { border-collapse: collapse; width: 100%; font-size: 10pt; margin: 4px 0 9px; break-inside: avoid; }
th, td { border: 1px solid #000; padding: 3px 6px; text-align: left; vertical-align: top; }
img { display: block; max-width: 100%; margin: 6px auto 2px; break-inside: avoid; filter: grayscale(100%); }
p > em:only-child { display: block; text-align: center; font-size: 9.5pt; }
h2#appendix-a-code-for-problem-1 { break-before: page; }
"""


def inline_includes(text):
    # {{include:path}} -> file contents, so the appendix always matches the code that ran
    return re.sub(
        r"\{\{include:(.+?)\}\}",
        lambda m: (HERE / m.group(1)).read_text(encoding="utf-8").rstrip(),
        text,
    )


CODE_LINKS = """## Code for Problem 1

| File | What it does |
|---|---|
| [problem1/q1_books.py](problem1/q1_books.py) | Q1: books from the Open Library API into SQLite |
| [problem1/q2_scores.py](problem1/q2_scores.py) | Q2: scores from an API, average, bar chart |
| [problem1/q3_csv_import.py](problem1/q3_csv_import.py) | Q3: users from a CSV into SQLite |
| [problem1/test_problem1.py](problem1/test_problem1.py) | offline tests for all three |
| [problem1/data/](problem1/data/) | sample `students.json` and `users.csv` |
"""


def write_readme(md_src):
    """GitHub copy of the answers: code linked instead of inlined, paths from the repo root."""
    readme = (md_src.split("## Appendix A")[0]
              .replace("The code for Problem 1 is in Appendix A", "The code for Problem 1 is in [`problem1/`](problem1/)")
              .replace("Submitted by Kushagra, December 2026",
                       "Submitted by Kushagra, December 2026. The same answers as a PDF: [answers/response.pdf](answers/response.pdf)")
              .replace("../problem1/", "problem1/")
              .replace("](chatbot_architecture", "](answers/chatbot_architecture"))
    (HERE.parent / "README.md").write_text(readme + CODE_LINKS, encoding="utf-8")


def main():
    md_src = (HERE / "response.md").read_text(encoding="utf-8")
    write_readme(md_src)
    md_text = inline_includes(md_src)
    body = markdown.markdown(md_text, extensions=["tables", "fenced_code", "toc"])
    html = f'<!DOCTYPE html><html><head><meta charset="utf-8"><title>AccuKnox assignment response</title><style>{CSS}</style></head><body>{body}</body></html>'
    html_path = HERE / "response.html"
    html_path.write_text(html, encoding="utf-8")

    pdf_path = HERE / "response.pdf"
    subprocess.run(
        [EDGE, "--headless", "--disable-gpu", "--no-pdf-header-footer",
         f"--print-to-pdf={pdf_path}", html_path.as_uri()],
        check=True, timeout=120,
    )
    print(f"Wrote {pdf_path}")


if __name__ == "__main__":
    main()

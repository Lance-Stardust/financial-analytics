"""Render the Chinese analysis report to portable HTML and A4 PDF."""

from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory

from playwright.sync_api import sync_playwright


DOCS = Path(__file__).resolve().parents[1] / "docs"
STYLE = """
<style>
:root { color-scheme: light; }
html { background: #e9edf2; }
body { box-sizing: border-box; margin: 2rem auto; padding: 2.8rem 3.1rem;
       max-width: 940px; color: #263348; background: white;
       font: 15px/1.75 'Noto Sans CJK SC', 'Microsoft YaHei', sans-serif; }
h1, h2, h3 { color: #17274a; line-height: 1.45; break-after: avoid; }
h1 { font-size: 2.05rem; margin: 0 0 1.2rem; }
h2 { font-size: 1.35rem; margin: 1.65rem 0 .8rem; padding-bottom: .35rem;
     border-bottom: 1px solid #dce4f2; }
h3 { font-size: 1.05rem; margin-top: 1.1rem; }
p, ul, ol { margin: .65rem 0; }
li + li { margin-top: .28rem; }
a { color: #234ab1; overflow-wrap: anywhere; }
table { display: table; width: 100%; font-size: .9em; border-collapse: collapse; margin: 1rem 0; }
tbody { border: 0; }
th, td { border-bottom: 1px solid #e0e6ef; padding: .4rem .6rem; }
th { border-top: 1px solid #dce4f2; background: #edf2fb; color: #17274a; }
thead { display: table-header-group; }
tr, figure { break-inside: avoid; }
figure { margin: 1.2rem 0; }
img { max-width: 100%; max-height: 460px; object-fit: contain; }
figcaption, blockquote { color: #52617a; }
blockquote { margin: 1rem 0; padding: .6rem 1rem; border-left: 3px solid #456adc;
             background: #f0f4fc; }
hr { border: 0; border-top: 1px solid #dce4f2; margin: 1.4rem 0; }
code { font-size: .9em; }
@media (max-width: 620px) {
    body { margin: 0; padding: 1.1rem; }
    table { display: block; overflow: auto; }
}
@media print {
    html, body { background: white; }
    body { margin: 0; padding: 0; font-size: 10pt; print-color-adjust: exact;
           -webkit-print-color-adjust: exact; }
    h1 { font-size: 21pt; }
    h2 { font-size: 13pt; }
    h3 { font-size: 11pt; }
    table { display: table; overflow: visible; }
    img { max-height: 112mm; }
    p { orphans: 3; widows: 3; }
}
</style>
"""


def render():
    with TemporaryDirectory() as temporary_dir:
        style_path = Path(temporary_dir) / "report-style.html"
        style_path.write_text(STYLE, encoding="utf-8")
        subprocess.run(
            ["pandoc", "analysis.md", "--from=gfm+implicit_figures", "--standalone",
             "--embed-resources", "--include-in-header", str(style_path),
             "--metadata", "lang=zh-CN", "--metadata", "pagetitle=微软上市公司财务分析报告",
             "--output", "analysis.html"],
            cwd=DOCS,
            check=True,
        )

    html_path = DOCS / "analysis.html"
    html_text = html_path.read_text(encoding="utf-8")
    html_text = "\n".join(line.rstrip() for line in html_text.splitlines()) + "\n"
    html_path.write_text(html_text, encoding="utf-8")

    with sync_playwright() as playwright:
        chromium = shutil.which("chromium") or shutil.which("chromium-browser")
        browser = playwright.chromium.launch(executable_path=chromium, args=["--no-sandbox"])
        page = browser.new_page()
        page.set_content(html_text)
        page.evaluate("document.fonts.ready")
        image_status = page.locator("img").evaluate_all("images => images.map(image => image.complete && image.naturalWidth > 0)")
        assert image_status and all(image_status), "Report chart images failed to render"
        page.pdf(
            path=DOCS / "analysis.pdf",
            format="A4",
            print_background=True,
            margin={"top": "14mm", "right": "15mm", "bottom": "14mm", "left": "15mm"},
        )
        browser.close()


if __name__ == "__main__":
    render()

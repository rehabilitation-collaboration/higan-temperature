"""Convert manuscript.md to PDF via weasyprint for EarthArXiv submission."""
from pathlib import Path
import re
import markdown
from weasyprint import HTML

BASE_DIR = Path(__file__).parent
INPUT = BASE_DIR / "manuscript" / "manuscript.md"
SUPP_INPUT = BASE_DIR / "manuscript" / "supplementary.md"
OUTPUT = BASE_DIR / "output" / "manuscript.pdf"
FIGURES_DIR = BASE_DIR / "output" / "figures" / "manuscript"

# EarthArXiv coversheet
COVERSHEET = """
<div class="coversheet">
<p class="preprint-notice">
<strong>This is a non-peer-reviewed preprint submitted to EarthArXiv.</strong>
</p>
<p class="preprint-notice" style="font-size: 10pt; margin-top: 0.5em;">
Subsequent versions of this manuscript may have slightly different content.
If accepted for publication, the final version will be available via the
"Peer-reviewed Publication DOI" link on this page.
</p>
</div>
<hr>
"""

CSS = """
@page {
    size: letter;
    margin: 2.5cm;
    @bottom-center { content: counter(page); font-size: 10pt; }
}
body {
    font-family: "Times New Roman", Times, serif;
    font-size: 12pt;
    line-height: 1.8;
    color: #000;
}
h1 { font-size: 16pt; text-align: center; margin-bottom: 0.5em; }
h2 { font-size: 14pt; margin-top: 1.5em; }
h3 { font-size: 12pt; margin-top: 1.2em; }
p { text-align: justify; margin-bottom: 0.8em; }
table {
    border-collapse: collapse;
    width: 100%;
    margin: 1em 0;
    font-size: 9pt;
    page-break-inside: avoid;
}
th, td {
    border: 1px solid #000;
    padding: 3px 6px;
    text-align: left;
}
th { background-color: #f0f0f0; font-weight: bold; }
hr { border: none; border-top: 1px solid #ccc; margin: 1.5em 0; }
sup { font-size: 0.8em; }
img {
    max-width: 100%;
    height: auto;
    margin: 1em 0;
    page-break-inside: avoid;
}
.coversheet {
    text-align: center;
    padding: 2em 0;
}
.preprint-notice {
    font-size: 12pt;
    color: #333;
}
.figure-block {
    page-break-inside: avoid;
    margin: 1.5em 0;
}
.figure-block img {
    display: block;
    margin: 0 auto;
}
.figure-caption {
    font-size: 10pt;
    text-align: justify;
    margin-top: 0.5em;
}
"""

# Figure mapping: legend text pattern -> file
FIGURE_FILES = {
    "Figure 1": "fig1_boxplot_spring_autumn.png",
    "Figure 2": "fig2_tokyo_annual_profile.png",
    "Figure 3": "fig3_temporal_trends_autumn.png",
    "Figure 4": "fig4_latitude_comparison.png",
    "Figure 5": "fig5_era_comparison_autumn.png",
    "Figure 6": "fig6_offset_histograms.png",
}

with open(INPUT, encoding="utf-8") as f:
    md_text = f.read()

html_body = markdown.markdown(md_text, extensions=["tables", "smarty"])

# Insert figures at the end (after figure legends section)
figures_html = '\n<div style="page-break-before: always;"></div>\n<h2>Figures</h2>\n'
for fig_label, fig_file in FIGURE_FILES.items():
    fig_path = FIGURES_DIR / fig_file
    if fig_path.exists():
        figures_html += f"""
<div class="figure-block">
<img src="{fig_path}" alt="{fig_label}">
<p class="figure-caption"><strong>{fig_label}.</strong></p>
</div>
"""

html_body += figures_html

# Append supplementary materials
if SUPP_INPUT.exists():
    with open(SUPP_INPUT, encoding="utf-8") as f:
        supp_text = f.read()
    supp_html = markdown.markdown(supp_text, extensions=["tables", "smarty"])
    html_body += '\n<div style="page-break-before: always;"></div>\n' + supp_html

html_doc = f"""<!DOCTYPE html>
<html lang="en">
<head><meta charset="utf-8"><style>{CSS}</style></head>
<body>
{COVERSHEET}
{html_body}
</body>
</html>"""

OUTPUT.parent.mkdir(parents=True, exist_ok=True)
HTML(string=html_doc, base_url=str(BASE_DIR)).write_pdf(str(OUTPUT))
print(f"PDF generated: {OUTPUT}")

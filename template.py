"""HTML page template; the styling lives in styles.css next to this file."""

from pathlib import Path

from .latex import KATEX_HEAD

CSS_TEMPLATE_PATH = Path(__file__).with_name("styles.css")

HTML_WRAPPER = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{{TITLE}}</title>
<style>
{{CSS}}
</style>
{{HEAD_EXTRA}}
</head>
<body>
{{BODY}}
</body>
</html>
"""


# Page widths for the long (single tall page) layout: (portrait, landscape).
PAGE_WIDTHS = {
    "A4": ("210mm", "297mm"),
    "Letter": ("8.5in", "11in"),
    "Legal": ("8.5in", "14in"),
}

# Chrome fails to print pages much taller than ~55,000pt, so a longer document is
# split into as few equal-height pages as fit under this limit (in CSS px).
MAX_LONG_PAGE_PX = 50000 * 96 // 72

# The long layout drops the page margin and pads the body instead, so the measured
# height includes the top and bottom margin. The body gets the page width so text
# wraps the same on screen (where it is measured) as in print.
LONG_PAGE_CSS = """
@page {
    size: {{WIDTH}} 297mm;
    margin: 0;
}

body {
    width: {{WIDTH}};
    padding: {{MARGIN}};
}
"""

# Runs after everything (including KaTeX and web fonts) has loaded: measures the
# document and sets the page height to fit it. Chrome prints after this.
LONG_PAGE_SCRIPT = """
<script>
window.addEventListener("load", async function () {
    await document.fonts.ready;
    var maxHeight = {{MAX_HEIGHT}};
    // Measure the body, not the document: the document is at least as tall as the
    // browser window, which would leave a blank band under short documents.
    // A few px of slack so rounding never spills a sliver onto an extra page.
    var height = Math.ceil(document.body.getBoundingClientRect().height) + 4;
    var pages = Math.ceil(height / maxHeight);
    var pageHeight = Math.ceil(height / pages);
    var style = document.createElement("style");
    style.textContent = "@page { size: {{WIDTH}} " + pageHeight + "px; margin: 0; }";
    document.head.appendChild(style);
});
</script>
"""


def build_css(page_size: str, margin: str, landscape: bool, long_page: bool = False) -> str:
    orientation = "landscape" if landscape else "portrait"
    css = (
        CSS_TEMPLATE_PATH.read_text(encoding="utf-8")
        .replace("{{PAGE_SIZE}}", page_size)
        .replace("{{ORIENTATION}}", orientation)
        .replace("{{MARGIN}}", margin)
    )
    if long_page:
        css += (
            LONG_PAGE_CSS
            .replace("{{WIDTH}}", long_page_width(page_size, landscape))
            .replace("{{MARGIN}}", margin)
        )
    return css


def long_page_width(page_size: str, landscape: bool) -> str:
    portrait_width, landscape_width = PAGE_WIDTHS[page_size]
    return landscape_width if landscape else portrait_width


def build_html(
    title: str,
    body: str,
    page_size: str,
    margin: str,
    landscape: bool,
    with_math: bool,
    long_page: bool = False,
) -> str:
    head_extra = KATEX_HEAD if with_math else ""
    if long_page:
        head_extra += (
            LONG_PAGE_SCRIPT
            .replace("{{WIDTH}}", long_page_width(page_size, landscape))
            .replace("{{MAX_HEIGHT}}", str(MAX_LONG_PAGE_PX))
        )
    return (
        HTML_WRAPPER
        .replace("{{TITLE}}", title)
        .replace("{{CSS}}", build_css(page_size, margin, landscape, long_page))
        .replace("{{HEAD_EXTRA}}", head_extra)
        .replace("{{BODY}}", body)
    )

"""Markdown to HTML Conversion."""

import re
import sys

try:
    from markdown_it import MarkdownIt
    HAS_MARKDOWN_IT = True
except ImportError:
    HAS_MARKDOWN_IT = False

try:
    import markdown
    HAS_MARKDOWN_LIB = True
except ImportError:
    HAS_MARKDOWN_LIB = False

INSTALL_HINT = (
    f"{sys.executable} -m pip install --user --break-system-packages markdown-it-py "
    "(the extra flags are needed on Homebrew Python; or install it in a virtualenv)"
)


def convert_markdown_to_html(md_text: str) -> str:
    """Convert Markdown text to HTML."""
    if HAS_MARKDOWN_IT:
        # CommonMark parses the way GitHub does: a list right after a line of text,
        # and fenced code inside list items, both render. Python-Markdown misses these.
        md = MarkdownIt("commonmark", {"html": True, "breaks": True}).enable(["table", "strikethrough"])
        return md.render(md_text)
    if HAS_MARKDOWN_LIB:
        print(
            "Warning: markdown-it-py is not installed, so lists directly under a line of text "
            f"and code blocks inside lists may not render. Install it with: {INSTALL_HINT}",
            file=sys.stderr,
        )
        extensions = [
            "markdown.extensions.tables",
            "markdown.extensions.fenced_code",
            "markdown.extensions.toc",
            "markdown.extensions.nl2br",
            "markdown.extensions.sane_lists",
            "markdown.extensions.admonition",
        ]
        return markdown.markdown(dedent_fences(md_text), extensions=extensions)

    print(
        "Warning: no Markdown library is installed, so tables, lists, bold text, links and "
        f"inline code will show as raw text. Install one with: {INSTALL_HINT}",
        file=sys.stderr,
    )
    return convert_markdown_minimal(md_text)


FENCE_OPEN_RE = re.compile(r"^( +)(`{3,}|~{3,})(.*)$")


def dedent_fences(md_text: str) -> str:
    """Move indented fenced code blocks (e.g. inside a list item) to column 0.

    Python-Markdown's fenced_code only sees fences that start a line. An indented
    one, as under a numbered step, becomes inline code instead: the language tag
    (```sh) shows up as text and the lines run together. Removing the fence's
    indent from the fence and its contents makes it a real code block again. The
    list item ends there, but the code renders correctly.
    """
    out = []
    lines = md_text.split("\n")
    i = 0
    while i < len(lines):
        match = FENCE_OPEN_RE.match(lines[i])
        if not match:
            out.append(lines[i])
            i += 1
            continue

        indent, fence, _ = match.groups()
        close_re = re.compile(rf"^ *{re.escape(fence[0])}{{{len(fence)},}}\s*$")
        end = i + 1
        while end < len(lines) and not close_re.match(lines[end]):
            end += 1
        if end == len(lines):
            # No closing fence: leave the rest untouched
            out.extend(lines[i:])
            break

        # Python-Markdown needs a blank line before a fenced block
        if out and out[-1].strip():
            out.append("")
        for line in lines[i:end + 1]:
            out.append(line[len(indent):] if line.startswith(indent) else line.lstrip(" "))
        i = end + 1

    return "\n".join(out)


def convert_markdown_minimal(md_text: str) -> str:
    """Minimal pure Python fallback: headings, rules, paragraphs and fenced code only."""
    html_lines = []
    in_code_block = False

    for line in dedent_fences(md_text).split("\n"):
        if line.startswith("```"):
            if in_code_block:
                html_lines.append("</code></pre>")
                in_code_block = False
            else:
                html_lines.append("<pre><code>")
                in_code_block = True
            continue

        if in_code_block:
            html_lines.append(line.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))
            continue

        if line.startswith("# "):
            html_lines.append(f"<h1>{line[2:].strip()}</h1>")
        elif line.startswith("## "):
            html_lines.append(f"<h2>{line[3:].strip()}</h2>")
        elif line.startswith("### "):
            html_lines.append(f"<h3>{line[4:].strip()}</h3>")
        elif line.startswith("#### "):
            html_lines.append(f"<h4>{line[5:].strip()}</h4>")
        elif line.strip() == "---":
            html_lines.append("<hr>")
        elif line.strip():
            html_lines.append(f"<p>{line.strip()}</p>")

    return "\n".join(html_lines)

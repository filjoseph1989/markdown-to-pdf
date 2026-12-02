# markdown-to-pdf

Convert Markdown (`.md`) documents to clean, print-ready PDFs using a headless browser.

## Features

- GitHub-Flavored Markdown: tables, task lists, fenced code, strikethrough
- GitHub Alerts: `> [!NOTE]`, `> [!TIP]`, `> [!IMPORTANT]`, `> [!WARNING]`, `> [!CAUTION]`
- LaTeX math: `$...$` inline and `$$...$$` display, rendered with KaTeX
- Local images resolved relative to the Markdown file
- YAML frontmatter rendered at the top of the document
- Page size (A4, Letter, Legal), margins and landscape orientation
- Single file or a whole directory at once
- One long page with no page breaks (`--long`), for reading on screen

## Requirements

- Python 3.9+
- A renderer, tried in this order:
  1. Google Chrome, Brave, Microsoft Edge or Chromium (recommended)
  2. [WeasyPrint](https://weasyprint.org/)
  3. [wkhtmltopdf](https://wkhtmltopdf.org/)
- [markdown-it-py](https://github.com/executablebooks/markdown-it-py) (recommended):

  ```bash
  python3 -m pip install markdown-it-py
  ```

  Without it, Python-Markdown is used if installed (some nested lists and code blocks may not
  render), and as a last resort a bare converter that handles only headings and paragraphs.
- Internet access when the document contains math (KaTeX loads from a CDN).

## Installation

The repository is the Python package itself, so clone it into a folder named `md_to_pdf`:

```bash
git clone https://github.com/filjoseph1989/markdown-to-pdf.git md_to_pdf
```

## Usage

Run it from the folder that contains `md_to_pdf`:

```bash
# Single file -> notes.pdf next to notes.md
python3 md_to_pdf notes.md

# Choose the output path
python3 md_to_pdf notes.md -o ~/Desktop/notes.pdf

# Letter size, landscape, wider margins, open when done (macOS)
python3 md_to_pdf report.md --page-size Letter --landscape --margin 25mm --open

# Every .md file in a directory
python3 md_to_pdf docs/
```

`python3 -m md_to_pdf ...` works too.

### From any directory

Put the folder *above* `md_to_pdf` on `PYTHONPATH`, then run it as a module:

```bash
PYTHONPATH=/path/to/parent python3 -m md_to_pdf notes.md
```

Use a Python that has markdown-it-py installed (e.g. `python3.13` if that's where you installed it).
Otherwise it falls back to a more limited converter (see Requirements).

For a short command, add an alias to `~/.zshrc` (or `~/.bashrc`):

```bash
alias md2pdf='PYTHONPATH=/path/to/parent python3 -m md_to_pdf'
alias md2longpdf='md2pdf --long'   # optional: one long page, see below
```

Run `source ~/.zshrc` in terminals that are already open. New terminals pick it up automatically. Then:

```bash
md2pdf notes.md
md2pdf report.md --landscape --open
md2pdf docs/
```

### Options

| Option | Description | Default |
|---|---|---|
| `input` | Markdown file or directory of Markdown files | — |
| `-o`, `--output` | Output PDF path (for a directory input: an existing output directory) | Same name, `.pdf` |
| `--page-size` | `A4`, `Letter` or `Legal` | `A4` |
| `--margin` | CSS page margin, e.g. `20mm` | `18mm` |
| `--landscape` | Landscape orientation | Off |
| `--long` | Put the whole document on one tall page with no page breaks (needs a Chromium-based browser) | Off |
| `--browser` | Path to a Chrome/Chromium/Brave/Edge executable | Auto-detected |
| `--keep-html` | Keep the intermediate HTML file for debugging | Off |
| `--open` | Open the PDF after conversion (macOS only) | Off |
| `--delete-md` | Delete the source `.md` file after a successful conversion | Off |
| `--append PDF` | Add the converted file as new pages at the end of `PDF` (needs pypdf) | Off |
| `--combine` | Join all inputs (Markdown, PDFs, directories) into the one PDF named by `-o` (needs pypdf) | Off |

### Appending to an existing PDF

`--append` renders a single Markdown file and adds its pages after the last page of an existing PDF.
The new content always starts on a fresh page. It needs [pypdf](https://pypi.org/project/pypdf/):

```bash
python3 -m pip install pypdf
```

```bash
# Add chapter2.md to the end of book.pdf (book.pdf is updated in place)
python3 md_to_pdf chapter2.md --append book.pdf

# Keep book.pdf unchanged and write the combined PDF elsewhere
python3 md_to_pdf chapter2.md --append book.pdf -o book-v2.pdf
```

If the target PDF doesn't exist yet, it is created from the Markdown file, so you can build a
document up one file at a time. `--append` doesn't accept a directory.

### Combining files into one PDF

`--combine` takes any number of inputs and joins them, in the order given, into the single PDF
named by `-o`. Each input can be:

- a Markdown file: converted, then added
- a PDF: added as it is
- a directory: its `.md` files are added in name order

Each input starts on a new page. Like `--append`, it needs pypdf.

```bash
# Several Markdown files into one PDF
python3 md_to_pdf intro.md chapter1.md chapter2.md --combine -o book.pdf

# Mix existing PDFs, Markdown and a directory
python3 md_to_pdf cover.pdf intro.md chapters/ appendix.pdf --combine -o book.pdf
```

With `--delete-md`, the Markdown sources are deleted only after the combined PDF is written. If any
file fails to convert, nothing is written.

### One long page (`md2longpdf`)

`--long` puts the whole document on one page sized to fit the content, so nothing is split across
pages: no code block, table or image is cut in half. It's still a normal PDF that opens anywhere,
and on screen it reads like one long scroll. The page is as wide as `--page-size` (and
`--landscape`), with `--margin` around the content.

```bash
python3 md_to_pdf notes.md --long
md2longpdf notes.md        # with the alias above
```

Notes:

- It's meant for screens. It won't print well on normal paper; use the default paged output for that.
- It needs Chrome, Brave, Edge or Chromium. WeasyPrint and wkhtmltopdf can't size the page to the content.
- Chrome can't print a page much taller than about 19 m (~55,000 pt). A longer document is split
  into as few equal tall pages as needed.
- It works with `--append`, `--combine` and directories too. Each Markdown file becomes its own long page.

### From Python

```python
from pathlib import Path
from md_to_pdf import render_markdown_file

render_markdown_file(Path("notes.md"), page_size="Letter", landscape=True)
render_markdown_file(Path("notes.md"), long_page=True)  # one long page
```

## How it works

Markdown → HTML → PDF:

| Module | Role |
|---|---|
| `cli.py` | Command-line arguments; single file vs. directory |
| `converter.py` | The pipeline |
| `preprocess.py` | Frontmatter, GitHub alerts, task lists |
| `latex.py` | Protects `$...$` math from Markdown and hands it to KaTeX |
| `md_html.py` | Markdown → HTML (markdown-it-py, Python-Markdown, or bare fallback) |
| `template.py` | Builds the full HTML page (and sizes the page for `--long`) |
| `styles.css` | All PDF styling — edit this to change the look |
| `renderers.py` | Finds a browser and prints the HTML to PDF |
| `merge.py` | Joins PDFs (`--append`, `--combine`) |

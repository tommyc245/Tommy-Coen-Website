"""Install the one-page PDF exported from the master Word resume.

Edit Thomas_Coen_Resume.docx in Word and export it as PDF first. This helper
copies that PDF without rebuilding its content or changing its formatting.

Usage: python scripts/build_resume.py [path/to/Thomas_Coen_Resume.pdf]
Requires pypdf. Defaults to the PDF in the current user's Downloads folder.
"""

import argparse
from hashlib import sha256
from pathlib import Path
import re
import shutil

from pypdf import PdfReader


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "pdf", nargs="?", type=Path,
        default=Path.home() / "Downloads" / "Thomas_Coen_Resume.pdf",
    )
    args = parser.parse_args()
    source = args.pdf.resolve()
    if not source.is_file():
        parser.error(f"PDF not found: {source}. Export the master resume from Word first.")
    reader = PdfReader(source)
    if len(reader.pages) != 1:
        parser.error("The resume must be one page. Check the Word export before publishing.")
    if not (reader.pages[0].extract_text() or "").strip():
        parser.error("The PDF has no extractable text. Export a text PDF from Word.")

    root = Path(__file__).resolve().parents[1]
    output = root / "resume.pdf"
    if source != output:
        shutil.copyfile(source, output)
    version = sha256(output.read_bytes()).hexdigest()[:12]
    page = root / "resume.html"
    html = page.read_text(encoding="utf-8")
    html = re.sub(
        r'((?:href|src)="resume\.pdf)(?:\?v=[^"#]*)?',
        rf'\1?v={version}', html,
    )
    page.write_text(html, encoding="utf-8")
    print(f"Installed the Word-exported PDF: {output} (1 page, version {version})")


if __name__ == "__main__":
    main()

"""Generate Word and PDF certificates from a Word template and a list of names."""

import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pandas as pd
from docxtpl import DocxTemplate

ROOT = Path(__file__).resolve().parent
NAME_COLUMN = "certificate_name"
ENGINES = {"word": "MS Word", "libreoffice": "LibreOffice"}
# LibreOffice is often not on PATH on macOS and Windows.
SOFFICE_PATHS = (
    "/Applications/LibreOffice.app/Contents/MacOS/soffice",
    r"C:\Program Files\LibreOffice\program\soffice.exe",
)


class CertificateError(Exception):
    """A problem the user can fix, shown without a traceback."""


def read_rows(path):
    """Read a CSV or Excel file into one dictionary of strings per certificate."""
    path = Path(path)
    if not path.is_file():
        raise CertificateError(f"Data file not found: {path}")
    # keep_default_na=False keeps names such as "NA" or "Null" as text.
    options = {"dtype": str, "keep_default_na": False}
    try:
        if path.suffix.lower() == ".xlsx":
            table = pd.read_excel(path, **options)
        else:
            table = pd.read_csv(path, encoding="utf-8-sig", **options)
    except UnicodeDecodeError as error:
        raise CertificateError(f"Save {path.name} as UTF-8 and try again.") from error
    except pd.errors.EmptyDataError as error:
        raise CertificateError(f"{path.name} is empty.") from error

    if NAME_COLUMN not in table.columns:
        raise CertificateError(f"{path.name} needs a '{NAME_COLUMN}' column.")

    rows = [row for row in table.to_dict("records") if row[NAME_COLUMN].strip()]
    if not rows:
        raise CertificateError(f"{path.name} has no names.")
    for row in rows:
        row[NAME_COLUMN] = row[NAME_COLUMN].strip()
    return rows


def file_stem(index, name):
    """Build a file name that is valid on Linux, macOS and Windows."""
    safe = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", name)
    # File names are limited to 255 bytes, and one letter can take up to four.
    safe = safe.encode()[:200].decode(errors="ignore").rstrip(" .")
    return f"{index} - {safe}"


def render(template, row, destination):
    """Fill the template with one row and save it as a Word file."""
    document = DocxTemplate(template)
    # autoescape keeps names with &, < or > from breaking the document.
    document.render(row, autoescape=True)
    document.save(destination)


def find_libreoffice():
    for command in ("libreoffice", "soffice", *SOFFICE_PATHS):
        found = shutil.which(command)
        if found:
            return found
    raise CertificateError("LibreOffice was not found. Install it, then try again.")


def libreoffice_converter():
    command = find_libreoffice()

    def convert(docx):
        pdf = docx.with_suffix(".pdf")
        pdf.unlink(missing_ok=True)
        result = subprocess.run(
            [command, "--headless", "--convert-to", "pdf", "--outdir", docx.parent, docx],
            capture_output=True,
            text=True,
            errors="replace",
        )
        # LibreOffice can exit with 0 without writing a file.
        if result.returncode != 0 or not pdf.is_file():
            details = (result.stderr or result.stdout).strip()
            raise CertificateError(f"LibreOffice could not create {pdf.name}. {details}")

    return convert


def word_converter():
    if sys.platform not in ("win32", "darwin"):
        raise CertificateError("MS Word needs Windows or macOS. Use LibreOffice instead.")
    from docx2pdf import convert as docx2pdf

    def convert(docx):
        pdf = docx.with_suffix(".pdf")
        pdf.unlink(missing_ok=True)
        docx2pdf(str(docx), str(pdf))
        if not pdf.is_file():
            raise CertificateError(f"MS Word could not create {pdf.name}.")

    return convert


def generate(engine, data, template, output):
    """Create a Word file and a PDF for every row. Return the number of rows."""
    template = Path(template)
    if not template.is_file():
        raise CertificateError(f"Template not found: {template}")
    rows = read_rows(data)
    convert = libreoffice_converter() if engine == "libreoffice" else word_converter()

    output = Path(output).resolve()
    output.mkdir(parents=True, exist_ok=True)
    for index, row in enumerate(rows, start=1):
        docx = output / f"{file_stem(index, row[NAME_COLUMN])}.docx"
        print(f"Processing file: {index}/{len(rows)} | {row[NAME_COLUMN]}")
        render(template, row, docx)
        convert(docx)
    return len(rows)


def choose_engine():
    print("Certificate Generator")
    print("1. MS Word (needs MS Word on Windows or macOS)")
    print("2. LibreOffice (needs LibreOffice)")
    choice = input("Enter your choice (1 or 2): ").strip()
    engine = {"1": "word", "2": "libreoffice"}.get(choice)
    if not engine:
        raise CertificateError("Invalid choice.")
    return engine


def main(argv=None, engine=None):
    parser = argparse.ArgumentParser(description=__doc__)
    if engine is None:
        parser.add_argument("--engine", choices=ENGINES, help="asked for if left out")
    parser.add_argument("--data", default=ROOT / "data.csv", help="CSV or .xlsx file")
    parser.add_argument("--template", default=ROOT / "Certificate_Template.docx")
    parser.add_argument("--output", default=ROOT / "output", help="output folder")
    args = parser.parse_args(argv)

    try:
        engine = engine or args.engine or choose_engine()
        count = generate(engine, args.data, args.template, args.output)
    except CertificateError as error:
        sys.exit(f"Error: {error}")
    except (KeyboardInterrupt, EOFError):
        sys.exit("\nCancelled.")
    print(f"All done! {count} certificates are in {Path(args.output).resolve()}")

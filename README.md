# Python Certificate Generator

A simple Python script to generate certificates using a template Word document. The script allows you to easily create customized certificates by filling in placeholders with specific information.

## Features

- Uses a template Word document for certificate design.
- Generates both Word and PDF certificates.
- Easy customization with placeholder substitution.
- **Interactive launcher** to choose runtime: MS Word (`docx2pdf`) or LibreOffice (headless `soffice`) ✅

## Requirements

- Python 3.8+
- `docxtpl`, `pandas` (listed in `requirements.txt`)
- Optional: `docx2pdf` and Microsoft Word (for MS Word conversion on Windows)
- Optional: LibreOffice (`libreoffice` or `soffice`) for headless PDF conversion on Linux/Mac

## Usage

1. Install dependencies:

```zsh
pip install -r requirements.txt
```

1. Run the launcher and choose the desired runtime:

```zsh
uv run main.py
```

Example interaction:

```zsh
--------------------------------------------------
   Certificate Generator Selector
--------------------------------------------------
1. MS Word (Uses docx2pdf - Requires MS Word installed)
2. LibreOffice (Uses headless mode - Requires LibreOffice installed)
--------------------------------------------------
Enter your choice (1 or 2): 2

Launching libre_office_writer.py...

Processing file: 1/10 | 1 - Example Name 1
Processing file: 2/10 | 2 - Example Name 2
...
All done!
```

## Notes

- The original script has been split into two runners:
  - `ms_word_writer.py` — uses `docx2pdf` (Windows + MS Word)
  - `libre_office_writer.py` — converts using LibreOffice in headless mode
- Use the launcher (`main.py`) to run the appropriate workflow for your environment.

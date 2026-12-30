# Python Certificate Generator

Generate a Word file and a PDF certificate for every person in a list, from one Word template.

[![CI](https://github.com/dileepadev/python-certificate-generator/actions/workflows/ci.yml/badge.svg)](https://github.com/dileepadev/python-certificate-generator/actions/workflows/ci.yml)

## Features

- Design the certificate in Word, and put `{{certificate_name}}` where the name goes.
- Read the names from a CSV or Excel (`.xlsx`) file.
- Create the PDF files with MS Word or with LibreOffice.
- Names with any letters or symbols work, such as `Tom & Jerry` or `දිලීප`.

## Requirements

- [uv](https://docs.astral.sh/uv/), or Python 3.11 or newer
- One of these, to create the PDF files:
  - [LibreOffice](https://www.libreoffice.org/) on Linux, macOS or Windows
  - Microsoft Word on macOS or Windows

## Quick start

```bash
git clone https://github.com/dileepadev/python-certificate-generator.git
```

```bash
cd python-certificate-generator
```

```bash
uv run main.py
```

Choose MS Word or LibreOffice when asked. The sample data gives ten certificates in the `output` folder.

Without uv, install the requirements and run the script with Python:

```bash
pip install -r requirements.txt
```

```bash
python main.py
```

## Make your own certificates

1. Edit `Certificate_Template.docx`. Keep `{{certificate_name}}` where the name goes.
2. Put your list in a CSV or `.xlsx` file with a `certificate_name` column. Save a CSV file as UTF-8. An Excel file is read from its active sheet.
3. Run the generator with your file:

   ```bash
   uv run main.py --data my-list.csv --engine libreoffice
   ```

Any other column can be used in the template too. A column named `course` fills `{{course}}`. Use letters, numbers and underscores in column names.

Rows with an empty name are skipped. Each file is named with its number and the name. Characters that a file name cannot hold become `_`. A new run replaces files with the same names.

### Options

| Option | Meaning | Default |
| --- | --- | --- |
| `--data` | CSV or `.xlsx` file with the names | `data.csv` |
| `--template` | Word template | `Certificate_Template.docx` |
| `--output` | Folder for the certificates | `output` |
| `--engine` | `word` or `libreoffice` | Asked when you run it |

`ms_word_writer.py` and `libre_office_writer.py` run one engine without asking. They take the other three options.

### Private data

Keep real names and email addresses out of Git. The `production` folder and the `output` folder are ignored, so you can use:

```bash
uv run main.py --data production/data.csv --template production/Certificate_Template.docx --output production/output
```

## Development

```bash
uv run pytest
```

```bash
uv run ruff check .
```

```bash
uv run ruff format --check .
```

The code is in [certificate.py](certificate.py). See [CONTRIBUTING.md](CONTRIBUTING.md) before you open a pull request.

## License

[MIT](LICENSE)

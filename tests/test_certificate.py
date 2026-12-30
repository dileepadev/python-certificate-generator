import zipfile
from xml.etree import ElementTree

import openpyxl
import pytest

import certificate

TEMPLATE = certificate.ROOT / "Certificate_Template.docx"


def document_text(path):
    """Return the text of a Word file. Fails if its XML is broken."""
    with zipfile.ZipFile(path) as archive:
        root = ElementTree.fromstring(archive.read("word/document.xml"))
    return "".join(node.text or "" for node in root.iter() if node.tag.endswith("}t"))


@pytest.fixture
def fake_engine(monkeypatch):
    """Skip PDF conversion, which needs LibreOffice or MS Word."""
    converted = []
    monkeypatch.setattr(certificate, "libreoffice_converter", lambda: converted.append)
    return converted


def test_read_rows_skips_blank_names_and_keeps_na(tmp_path):
    data = tmp_path / "data.csv"
    data.write_text("\ufeffcertificate_name,other\n  Ann  ,x\n ,y\nNA,\n", encoding="utf-8")

    rows = certificate.read_rows(data)

    assert [row["certificate_name"] for row in rows] == ["Ann", "NA"]
    assert rows[0]["other"] == "x"


def test_read_rows_reads_excel(tmp_path):
    workbook = openpyxl.Workbook()
    workbook.active.append(["certificate_name"])
    workbook.active.append(["Ann"])
    workbook.save(tmp_path / "data.xlsx")

    assert certificate.read_rows(tmp_path / "data.xlsx") == [{"certificate_name": "Ann"}]


@pytest.mark.parametrize(
    ("content", "message"),
    [
        (b"", "is empty"),
        (b"name\nAnn\n", "needs a 'certificate_name' column"),
        (b"certificate_name\n", "has no names"),
        (b"certificate_name\nJos\xe9\n", "as UTF-8"),
    ],
)
def test_read_rows_explains_bad_files(tmp_path, content, message):
    data = tmp_path / "data.csv"
    data.write_bytes(content)

    with pytest.raises(certificate.CertificateError, match=message):
        certificate.read_rows(data)


@pytest.mark.parametrize(
    ("name", "stem"),
    [("AC/DC", "1 - AC_DC"), ('a<b>:"c"?', "1 - a_b___c__"), ("Ann Jr.", "1 - Ann Jr")],
)
def test_file_stem_removes_unsafe_characters(name, stem):
    assert certificate.file_stem(1, name) == stem


def test_file_stem_fits_the_file_system():
    assert len(f"{certificate.file_stem(9999, 'ද' * 500)}.docx".encode()) <= 255


@pytest.mark.parametrize("name", ["Ann Perera", "Tom & Jerry <Co>", "දිලීප බණ්ඩාර"])
def test_render_writes_the_name_as_given(tmp_path, name):
    destination = tmp_path / "out.docx"

    certificate.render(TEMPLATE, {"certificate_name": name}, destination)

    assert f"Presented to {name}" in document_text(destination)


def test_generate_makes_one_file_per_row(tmp_path, fake_engine):
    count = certificate.generate("libreoffice", certificate.ROOT / "data.csv", TEMPLATE, tmp_path)

    assert count == 10
    assert len(list(tmp_path.glob("*.docx"))) == 10
    assert [path.suffix for path in fake_engine] == [".docx"] * 10


def test_main_reports_a_missing_data_file(tmp_path, fake_engine):
    with pytest.raises(SystemExit, match="Data file not found"):
        certificate.main(["--engine", "libreoffice", "--data", str(tmp_path / "no.csv")])


def test_conversion_fails_when_no_pdf_is_written(tmp_path, monkeypatch):
    monkeypatch.setattr(certificate, "find_libreoffice", lambda: "soffice")
    result = certificate.subprocess.CompletedProcess([], 0, stdout="", stderr="boom")
    monkeypatch.setattr(certificate.subprocess, "run", lambda *args, **kwargs: result)

    with pytest.raises(certificate.CertificateError, match="boom"):
        certificate.libreoffice_converter()(tmp_path / "a.docx")


def test_word_engine_is_refused_on_linux(monkeypatch):
    monkeypatch.setattr(certificate.sys, "platform", "linux")

    with pytest.raises(certificate.CertificateError, match="Windows or macOS"):
        certificate.word_converter()

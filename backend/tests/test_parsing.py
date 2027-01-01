"""Tests for safe document parsing."""

import io
import zipfile
import zlib

import pytest

from app.services.parsing import ParseError, parse_document


def test_parse_txt() -> None:
    result = parse_document(b"Line one\nLine two", ".txt")
    assert result.text == "Line one\nLine two"
    assert result.pages == [(1, "Line one\nLine two")]


def test_parse_markdown_sections() -> None:
    result = parse_document(b"# Intro\nHello\n# Methods\nDetails", ".md")
    assert result.sections == [("Intro", "Hello"), ("Methods", "Details")]


def test_parse_docx() -> None:
    xml = (
        '<?xml version="1.0"?>'
        '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
        "<w:body><w:p><w:r><w:t>First paragraph</w:t></w:r></w:p>"
        "<w:p><w:r><w:t>Second paragraph</w:t></w:r></w:p></w:body></w:document>"
    )
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        archive.writestr("word/document.xml", xml)
    result = parse_document(buffer.getvalue(), ".docx")
    assert result.text == "First paragraph\nSecond paragraph"


def test_parse_pdf_flate_stream() -> None:
    stream = b"BT (Hello PDF) Tj ET"
    pdf = b"%PDF-1.4\n1 0 obj\n<<>>\nstream\n" + zlib.compress(stream) + b"\nendstream\n%%EOF"
    result = parse_document(pdf, ".pdf")
    assert "Hello PDF" in result.text


@pytest.mark.parametrize(
    "content,extension",
    [
        (b"not a zip", ".docx"),
        (b"%PDF-1.4\nno text here", ".pdf"),
        (b"data", ".exe"),
    ],
)
def test_parse_errors_handled_safely(content: bytes, extension: str) -> None:
    with pytest.raises(ParseError):
        parse_document(content, extension)

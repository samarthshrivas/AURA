"""Safe, bounded text extraction from TXT, Markdown, DOCX, and PDF documents."""

import io
import re
import xml.etree.ElementTree as ET
import zipfile
import zlib
from dataclasses import dataclass, field

MAX_PARSE_CHARS = 500_000
W_NS = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


class ParseError(ValueError):
    """Raised when a document cannot be parsed safely."""


@dataclass(frozen=True)
class ParsedDocument:
    text: str
    pages: list[tuple[int, str]] = field(default_factory=list)
    sections: list[tuple[str, str]] = field(default_factory=list)


def _parse_plain(content: bytes, extension: str) -> ParsedDocument:
    text = content.decode("utf-8", errors="replace")[:MAX_PARSE_CHARS]
    sections: list[tuple[str, str]] = []
    if extension == ".md":
        current_title = "Document"
        buffer: list[str] = []
        for line in text.splitlines():
            if line.startswith("#"):
                if buffer:
                    sections.append((current_title, "\n".join(buffer).strip()))
                current_title = line.lstrip("#").strip() or current_title
                buffer = []
            else:
                buffer.append(line)
        if buffer:
            sections.append((current_title, "\n".join(buffer).strip()))
    else:
        sections = [("Document", text)]
    return ParsedDocument(text=text, pages=[(1, text)], sections=sections)


def _parse_docx(content: bytes) -> ParsedDocument:
    try:
        with zipfile.ZipFile(io.BytesIO(content)) as archive:
            xml_bytes = archive.read("word/document.xml")
        root = ET.fromstring(xml_bytes)
    except (zipfile.BadZipFile, KeyError, ET.ParseError) as exc:
        raise ParseError("invalid DOCX document") from exc
    paragraphs = [
        "".join(node.text or "" for node in para.iter(f"{W_NS}t")).strip()
        for para in root.iter(f"{W_NS}p")
    ]
    text = "\n".join(p for p in paragraphs if p)[:MAX_PARSE_CHARS]
    return ParsedDocument(text=text, pages=[(1, text)], sections=[("Document", text)])


def _parse_pdf(content: bytes) -> ParsedDocument:
    """Extract text from uncompressed or FlateDecode PDF text streams."""
    chunks: list[str] = []
    for match in re.finditer(rb"stream\r?\n(.*?)\r?\nendstream", content, re.DOTALL):
        raw = match.group(1)
        try:
            decoded = zlib.decompress(raw)
        except zlib.error:
            decoded = raw
        for text_block in re.findall(rb"BT(.*?)ET", decoded, re.DOTALL):
            for literal in re.findall(rb"\((?:\\.|[^()\\])*\)", text_block):
                value = literal[1:-1].replace(b"\\(", b"(").replace(b"\\)", b")")
                chunks.append(value.decode("latin-1", errors="replace"))
    text = " ".join(chunks).strip()[:MAX_PARSE_CHARS]
    if not text:
        raise ParseError("PDF contains no extractable text (scanned PDFs are unsupported)")
    return ParsedDocument(text=text, pages=[(1, text)], sections=[("Document", text)])


def parse_document(content: bytes, extension: str) -> ParsedDocument:
    """Parse supported document bytes into bounded plain text with location hints."""
    ext = extension.lower()
    if ext in (".txt", ".md"):
        return _parse_plain(content, ext)
    if ext == ".docx":
        return _parse_docx(content)
    if ext == ".pdf":
        return _parse_pdf(content)
    raise ParseError(f"unsupported document type: {ext}")

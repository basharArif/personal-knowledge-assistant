from unittest.mock import patch, MagicMock
from pathlib import Path
import pytest

from pka.ingest import _get_file_content
from pka.exceptions import PKAFileError


def test_get_file_content_text(tmp_path: Path) -> None:
    text_file = tmp_path / "sample.txt"
    text_file.write_text("hello world", encoding="utf-8")

    assert _get_file_content(text_file) == "hello world"


def test_get_file_content_text_error(tmp_path: Path) -> None:
    missing_file = tmp_path / "missing.txt"
    with pytest.raises(PKAFileError):
        _get_file_content(missing_file)


@patch("pka.ingest.PyPDF2.PdfReader")
def test_get_file_content_pdf_success(mock_reader: MagicMock, tmp_path: Path) -> None:
    pdf_file = tmp_path / "doc.pdf"
    pdf_file.write_bytes(b"%PDF-1.4")

    mock_instance = MagicMock()
    mock_instance.pages = [MagicMock(), MagicMock()]
    mock_instance.pages[0].extract_text.return_value = "A"
    mock_instance.pages[1].extract_text.return_value = "B"
    mock_reader.return_value = mock_instance

    assert _get_file_content(pdf_file) == "AB"
    mock_reader.assert_called_once()


@patch("pka.ingest.PyPDF2.PdfReader", side_effect=Exception("boom"))
def test_get_file_content_pdf_error(mock_reader: MagicMock, tmp_path: Path) -> None:
    pdf_file = tmp_path / "bad.pdf"
    pdf_file.write_bytes(b"%PDF-1.4")

    with pytest.raises(PKAFileError):
        _get_file_content(pdf_file)

    mock_reader.assert_called_once()


@patch("pka.ingest.PyPDF2.PdfReader")
def test_get_file_content_pdf_with_none(mock_reader: MagicMock, tmp_path: Path) -> None:
    """Pages returning ``None`` should be ignored."""
    pdf_file = tmp_path / "none.pdf"
    pdf_file.write_bytes(b"%PDF-1.4")

    mock_instance = MagicMock()
    mock_instance.pages = [MagicMock(), MagicMock()]
    mock_instance.pages[0].extract_text.return_value = None
    mock_instance.pages[1].extract_text.return_value = "B"
    mock_reader.return_value = mock_instance

    assert _get_file_content(pdf_file) == "B"
    mock_reader.assert_called_once()


def test_get_file_content_unknown_extension(tmp_path: Path) -> None:
    """Files with unknown extensions are treated as text."""
    md_file = tmp_path / "README.md"
    md_file.write_text("text", encoding="utf-8")

    assert _get_file_content(md_file) == "text"


def test_get_file_content_invalid_utf8(tmp_path: Path) -> None:
    """Invalid UTF-8 raises ``PKAFileError``."""
    bad_file = tmp_path / "bad.txt"
    bad_file.write_bytes(b"\xff\xfe\xfd")

    with pytest.raises(PKAFileError):
        _get_file_content(bad_file)


@patch("pka.ingest.Image.open")
@patch("pka.ingest.pytesseract.image_to_string")
def test_get_file_content_image_no_text(mock_ocr: MagicMock, mock_image_open: MagicMock, tmp_path: Path) -> None:
    """Metadata returned when OCR finds no text."""
    img_path = tmp_path / "img.png"
    img_path.write_bytes(b"\x89PNG\r\n\x1a\n")

    img_mock = MagicMock()
    img_mock.format = "PNG"
    img_mock.size = (10, 10)
    mock_image_open.return_value.__enter__.return_value = img_mock
    mock_ocr.return_value = ""

    result = _get_file_content(img_path)

    assert result == "Image file: img.png, Format: PNG, Size: (10, 10)"
    mock_image_open.assert_called_once_with(img_path)
    mock_ocr.assert_called_once_with(img_mock)

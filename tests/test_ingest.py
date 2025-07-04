from unittest.mock import patch, MagicMock
from pathlib import Path
import pytest

from pka.ingest import ingest_file, _get_file_content
from pka.exceptions import PKAFileError, PKADatabaseError


@patch("pka.ingest.init_db")
@patch("pka.ingest.add_document")
@patch("pka.ingest._get_file_content")
def test_ingest_file_success(mock_get_file_content, mock_add_document, mock_init_db):
    """Test successful file ingestion."""
    mock_conn = MagicMock()
    mock_init_db.return_value = mock_conn

    mock_path = MagicMock(spec=Path)
    mock_path.__str__.return_value = "test/path/to/file.txt"  # type: ignore[attr-defined]
    mock_get_file_content.return_value = "test content"

    ingest_file(mock_path)

    mock_init_db.assert_called_once_with()
    mock_get_file_content.assert_called_once_with(mock_path)
    mock_add_document.assert_called_once_with(mock_conn, mock_path, "test content")


@patch("pka.ingest.init_db")
@patch("pka.ingest.add_document")
@patch("pka.ingest._get_file_content")
def test_ingest_file_empty_content(mock_get_file_content, mock_add_document, mock_init_db):
    """Test ingestion with empty file content."""
    mock_conn = MagicMock()
    mock_init_db.return_value = mock_conn

    mock_path = MagicMock(spec=Path)
    mock_path.__str__.return_value = "test/path/to/empty.txt"  # type: ignore[attr-defined]
    mock_get_file_content.return_value = ""

    ingest_file(mock_path)

    mock_init_db.assert_called_once_with()
    mock_get_file_content.assert_called_once_with(mock_path)
    mock_add_document.assert_not_called()


@patch("pka.ingest.init_db")
@patch("pka.ingest.add_document")
@patch("pka.ingest._get_file_content")
def test_ingest_file_read_error(mock_get_file_content, mock_add_document, mock_init_db):
    """Test ingestion when file reading fails."""
    mock_conn = MagicMock()
    mock_init_db.return_value = mock_conn

    mock_path = MagicMock(spec=Path)
    mock_path.__str__.return_value = "test/path/to/nonexistent.txt"  # type: ignore[attr-defined]
    mock_get_file_content.side_effect = PKAFileError("Failed to read file: File not found")

    with pytest.raises(PKAFileError, match="Failed to read file: File not found"):
        ingest_file(mock_path)

    mock_init_db.assert_called_once_with()
    mock_get_file_content.assert_called_once_with(mock_path)
    mock_add_document.assert_not_called()


@patch("pka.ingest.init_db", side_effect=PKADatabaseError("DB init error"))
@patch("pka.ingest.add_document")
@patch("pka.ingest._get_file_content")
def test_ingest_file_db_init_error(mock_get_file_content, mock_add_document, mock_init_db):
    """Test ingestion when database initialization fails."""
    mock_path = MagicMock(spec=Path)
    mock_path.__str__.return_value = "test/path/to/file.txt"  # type: ignore[attr-defined]

    with pytest.raises(PKADatabaseError, match="DB init error"):
        ingest_file(mock_path)

    mock_init_db.assert_called_once_with()
    mock_get_file_content.assert_not_called()
    mock_add_document.assert_not_called()


@patch("pka.ingest.init_db")
@patch("pka.ingest.add_document", side_effect=PKADatabaseError("Add doc error"))
@patch("pka.ingest._get_file_content")
def test_ingest_file_add_doc_error(mock_get_file_content, mock_add_document, mock_init_db):
    """Test ingestion when adding document to database fails."""
    mock_conn = MagicMock()
    mock_init_db.return_value = mock_conn

    mock_path = MagicMock(spec=Path)
    mock_path.__str__.return_value = "test/path/to/file.txt"  # type: ignore[attr-defined]
    mock_get_file_content.return_value = "test content"

    with pytest.raises(PKADatabaseError, match="Add doc error"):
        ingest_file(mock_path)

    mock_init_db.assert_called_once_with()
    mock_get_file_content.assert_called_once_with(mock_path)
    mock_add_document.assert_called_once_with(mock_conn, mock_path, "test content")


@patch("pka.ingest.init_db")
@patch("pka.ingest.add_document")
@patch("pka.ingest._get_file_content")
@patch("PyPDF2.PdfReader")
def test_ingest_pdf_success(mock_pdf_reader, mock_get_file_content, mock_add_document, mock_init_db):
    mock_conn = MagicMock()
    mock_init_db.return_value = mock_conn

    mock_path = MagicMock(spec=Path)
    mock_path.suffix = ".pdf"
    mock_path.__str__.return_value = "test/path/to/document.pdf"  # type: ignore[attr-defined]

    mock_reader_instance = MagicMock()
    mock_pdf_reader.return_value = mock_reader_instance
    mock_reader_instance.pages = [MagicMock(), MagicMock()]
    mock_reader_instance.pages[0].extract_text.return_value = "Page 1 content."
    mock_reader_instance.pages[1].extract_text.return_value = "Page 2 content."

    mock_get_file_content.return_value = "Page 1 content.Page 2 content."

    ingest_file(mock_path)

    mock_init_db.assert_called_once_with()
    mock_get_file_content.assert_called_once_with(mock_path)
    mock_add_document.assert_called_once_with(mock_conn, mock_path, "Page 1 content.Page 2 content.")


@patch("pka.ingest.init_db")
@patch("pka.ingest.add_document")
@patch("pka.ingest._get_file_content")
@patch("PyPDF2.PdfReader", side_effect=Exception("PDF read error"))
def test_ingest_pdf_read_error(mock_pdf_reader, mock_get_file_content, mock_add_document, mock_init_db):
    mock_conn = MagicMock()
    mock_init_db.return_value = mock_conn

    mock_path = MagicMock(spec=Path)
    mock_path.suffix = ".pdf"
    mock_path.__str__.return_value = "test/path/to/bad.pdf"  # type: ignore[attr-defined]

    mock_get_file_content.side_effect = PKAFileError("Failed to read PDF file test/path/to/bad.pdf: PDF read error")

    with pytest.raises(PKAFileError, match=r"Failed to read PDF file .*:"):
        ingest_file(mock_path)

    mock_init_db.assert_called_once_with()
    mock_get_file_content.assert_called_once_with(mock_path)
    mock_add_document.assert_not_called()


@patch("pka.ingest.init_db")
@patch("pka.ingest.add_document")
@patch("pka.ingest._get_file_content")
@patch("PIL.Image.open")
def test_ingest_image_success(mock_image_open, mock_get_file_content, mock_add_document, mock_init_db):
    mock_conn = MagicMock()
    mock_init_db.return_value = mock_conn

    mock_path = MagicMock(spec=Path)
    mock_path.suffix = ".png"
    mock_path.name = "image.png"
    mock_path.__str__.return_value = "test/path/to/image.png"  # type: ignore[attr-defined]

    mock_image_instance = MagicMock()
    mock_image_open.return_value.__enter__.return_value = mock_image_instance
    mock_image_instance.format = "PNG"
    mock_image_instance.size = (100, 200)

    mock_get_file_content.return_value = "Image file: image.png, Format: PNG, Size: (100, 200)"

    ingest_file(mock_path)

    mock_init_db.assert_called_once_with()
    mock_get_file_content.assert_called_once_with(mock_path)
    mock_add_document.assert_called_once_with(
        mock_conn, mock_path, "Image file: image.png, Format: PNG, Size: (100, 200)"
    )


@patch("pka.ingest.init_db")
@patch("pka.ingest.add_document")
@patch("pka.ingest._get_file_content")
@patch("PIL.Image.open", side_effect=Exception("Image open error"))
def test_ingest_image_read_error(mock_image_open, mock_get_file_content, mock_add_document, mock_init_db):
    mock_conn = MagicMock()
    mock_init_db.return_value = mock_conn

    mock_path = MagicMock(spec=Path)
    mock_path.suffix = ".jpg"
    mock_path.__str__.return_value = "test/path/to/bad.jpg"  # type: ignore[attr-defined]

    mock_get_file_content.side_effect = PKAFileError("Failed to read image file test/path/to/bad.jpg: Image open error")

    with pytest.raises(PKAFileError, match=r"Failed to read image file .*:"):
        ingest_file(mock_path)

    mock_init_db.assert_called_once_with()
    mock_get_file_content.assert_called_once_with(mock_path)
    mock_add_document.assert_not_called()


@patch("pka.ingest.Image.open")
@patch("pka.ingest.pytesseract.image_to_string")
def test_get_file_content_image_with_ocr(mock_ocr, mock_image_open):
    """Image content includes metadata and OCR text."""
    path = Path("image.png")
    mock_img = MagicMock()
    mock_img.format = "PNG"
    mock_img.size = (64, 64)
    mock_image_open.return_value.__enter__.return_value = mock_img
    mock_ocr.return_value = "hello"

    result = _get_file_content(path)

    assert result == "Image file: image.png, Format: PNG, Size: (64, 64)\nhello"
    mock_image_open.assert_called_once_with(path)
    mock_ocr.assert_called_once_with(mock_img)


@patch("pka.ingest.Image.open")
@patch("pka.ingest.pytesseract.image_to_string", side_effect=Exception("ocr err"))
def test_get_file_content_image_ocr_failure(mock_ocr, mock_image_open):
    """Metadata returned when OCR fails."""
    path = Path("image.png")
    mock_img = MagicMock()
    mock_img.format = "PNG"
    mock_img.size = (10, 20)
    mock_image_open.return_value.__enter__.return_value = mock_img

    result = _get_file_content(path)

    assert result == "Image file: image.png, Format: PNG, Size: (10, 20)"
    mock_image_open.assert_called_once_with(path)
    mock_ocr.assert_called_once_with(mock_img)

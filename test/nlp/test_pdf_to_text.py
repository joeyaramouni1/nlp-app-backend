from io import BytesIO

from fastapi import UploadFile

from website.nlp import PDFProcessor


def test_is_pdf():
    # Create a PDFProcessor instance with a PDF file
    file = UploadFile("test.pdf", file=BytesIO(b"some content"))
    processor = PDFProcessor(file)
    assert processor.is_pdf(), "The method did not recognize a PDF file."

    # Create a PDFProcessor instance with a non-PDF file
    file = UploadFile("test.txt", file=BytesIO(b"some content"))
    processor = PDFProcessor(file)
    assert not processor.is_pdf(), "The method wrongly recognized a non-PDF file as PDF."


def test_pdf_to_text():
    test_pdf = "website/pdf_file/pdf_test.pdf"
    file = UploadFile(test_pdf, file=BytesIO(b"some content"))
    processor = PDFProcessor(file)
    result = processor.pdf_to_text(test_pdf)
    assert "write a paragraph on the history of the calculator" in result

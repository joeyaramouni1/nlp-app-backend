from io import BytesIO

from fastapi import UploadFile

from website.nlp import is_pdf, pdf_to_text


def test_is_pdf():
    # Test with a PDF file
    file = UploadFile("test.pdf", file=BytesIO(b"some content"))
    assert is_pdf(file), "The function did not recognize a PDF file."

    # Test with a non-PDF file
    file = UploadFile("test.txt", file=BytesIO(b"some content"))
    assert not is_pdf(file), "The function wrongly recognized a non-PDF file as PDF."


def test_pdf_to_text():
    test_pdf = "website/pdf_file/pdf_test.pdf"
    result = pdf_to_text(test_pdf)
    assert "write a paragraph on the history of the calculator" in result

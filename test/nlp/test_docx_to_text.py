from io import BytesIO

from fastapi import UploadFile

from website.nlp import DocxProcessor


def test_is_doc():
    # Create a DocxProcessor instance with a .docx file
    file = UploadFile("test.docx", file=BytesIO(b"some content"))
    processor = DocxProcessor(file)
    assert processor.is_docx(), "The method did not recognize a .docx file."

    # Create a DocxProcessor instance with a non-.docx file
    file = UploadFile("test.doc", file=BytesIO(b"some content"))
    processor = DocxProcessor(file)
    assert not processor.is_docx(), "The method wrongly recognized a non-.docx file as .docx."


def test_docx_to_text():
    test_docx = "website/docx_file/docx_test.docx"
    file = UploadFile(test_docx, file=BytesIO(b"some content"))
    processor = DocxProcessor(file)
    result = processor.docx_to_text(test_docx)
    assert (
        "Vestibulum neque massa, scelerisque sit amet ligula eu" in result
    ), "The method did not extract the text from the .docx file correctly."

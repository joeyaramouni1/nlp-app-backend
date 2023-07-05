from website.nlp import pdf_to_text


def test_pdf_to_text():
    test_pdf = "website/pdf_file/pdf_test.pdf"
    result = pdf_to_text(test_pdf)
    assert "write a paragraph on the history of the calculator" in result

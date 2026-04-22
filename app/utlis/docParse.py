import os
from pypdf import PdfReader
from pathlib import Path


def parse_pdf(pdf_path):
    reader = PdfReader(pdf_path)

    text = ""
    for page in reader.pages:
        temp = page.extract_text()
        if temp:
            text += temp
    return text

def parse_md(md_path):
    text = Path(md_path).read_text()
    return text

if __name__ == "__main__":
    print(os.path.dirname(__file__))
    tempdocs = os.path.join(os.path.dirname(__file__), "..", "..", "tempdocs")
    path = os.path.join(tempdocs, "lorem-ipsum.pdf")
    #print(parse_pdf(path))

    md_path = os.path.join(tempdocs, "sample.md")
    print(parse_md(md_path))



import os
from pypdf import PdfReader
from pathlib import Path
from .googleCall import GoogleCall

class DocParse:
    def __init__(self):
        self.pdf_path = None
        self.md_path = None

    def return_context(self, file_path):
        if file_path.endswith(".pdf"):
            return self.parse_pdf(file_path)
        elif file_path.endswith(".md"):
            return self.parse_md(file_path)
        else:
            return None
    
    def parse_pdf(self, pdf_path):
        reader = PdfReader(pdf_path)
        text = ""
        for page in reader.pages:
            temp = page.extract_text()
            if temp:
                text += temp
        return text
    
    def parse_md(self, md_path):
        text = Path(md_path).read_text(encoding="utf-8")
        return text


if __name__ == "__main__":
    docParse = DocParse()
    context = docParse.return_context("sample.md")
    print(context)

    response = google_call("What am i trying to do here?", context)
    print(print_response(response))

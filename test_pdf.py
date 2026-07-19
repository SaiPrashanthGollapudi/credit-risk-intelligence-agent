from pypdf import PdfReader

reader = PdfReader("data/knowledge/pdfs/Underwriting.pdf")

for i, page in enumerate(reader.pages):
    text = page.extract_text()

    print(f"\n----- Page {i+1} -----\n")
    print(text[:1000] if text else "NO TEXT FOUND")
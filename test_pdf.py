import pdfplumber

pdf_path = "temp/kyoto02.pdf"  # 対象PDFを指定

with pdfplumber.open(pdf_path) as pdf:
    for i, page in enumerate(pdf.pages):
        print(f"\n--- Page {i+1} ---")
        print(page.extract_text())
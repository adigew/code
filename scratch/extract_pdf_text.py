import fitz # PyMuPDF

def extract_pdf_text():
    pdf_path = 'figures/overall.drawio.pdf'
    doc = fitz.open(pdf_path)
    print(f"Number of pages: {len(doc)}")
    for i, page in enumerate(doc):
        text = page.get_text()
        print(f"--- Page {i+1} Text ---")
        print(text)
        print("----------------------")
        
if __name__ == '__main__':
    extract_pdf_text()

import fitz

def locate_text():
    pdf_path = 'figures/overall.drawio.pdf'
    doc = fitz.open(pdf_path)
    page = doc[0]
    
    # Search for text
    rects = page.search_for("15 Models")
    print(f"Search results for '15 Models': {rects}")
    
    for r in rects:
        # Get surrounding text blocks to see font size/info
        for block in page.get_text("dict")["blocks"]:
            if "lines" in block:
                for line in block["lines"]:
                    for span in line["spans"]:
                        if "15 Models" in span["text"]:
                            print("Span info:")
                            print(span)

if __name__ == '__main__':
    locate_text()

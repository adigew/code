import re

def search_pdf_text():
    pdf_path = 'figures/overall.drawio.pdf'
    with open(pdf_path, 'rb') as f:
        content = f.read()
    
    # Try to find text matches in the PDF stream
    # PDFs often store text in (Text) Tj or [Text] TJ formats.
    # Also Draw.io embeds XML in a compressed block.
    print(f"File size: {len(content)} bytes")
    
    # Let's search for "15 Models" or "15" in plain text
    matches = re.findall(b'15\\s*Models', content, re.IGNORECASE)
    print(f"Direct '15 Models' matches in bytes: {matches}")
    
    # Let's search for '15' in any text-like patterns
    # or look for xml metadata
    if b'mxfile' in content or b'mxGraphModel' in content:
        print("Draw.io XML signature found in plain text!")
    else:
        # Check if there is compressed stream or XML
        print("No raw Draw.io XML signature found in plain text (could be compressed/encoded).")

if __name__ == '__main__':
    search_pdf_text()

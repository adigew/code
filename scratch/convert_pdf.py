import fitz  # PyMuPDF
import os

pdf_path = r"figures/qlora_pipeline_last.pdf"
png_path = r"figures/qlora_pipeline_last.png"

if os.path.exists(pdf_path):
    doc = fitz.open(pdf_path)
    page = doc.load_page(0)  # Load the first page
    
    # Increase resolution (zoom factor) for high quality (e.g., 300 dpi -> 4x zoom)
    zoom = 4
    mat = fitz.Matrix(zoom, zoom)
    pix = page.get_pixmap(matrix=mat)
    
    pix.save(png_path)
    w, h = pix.width, pix.height
    aspect_ratio = w / h
    print(f"Successfully converted PDF page to PNG: {png_path}")
    print(f"Dimensions: {w}x{h}, Aspect Ratio: {aspect_ratio:.2f}")
else:
    print(f"Error: {pdf_path} not found.")

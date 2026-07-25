import fitz

def find_bg_color():
    pdf_path = 'figures/overall.drawio.pdf'
    doc = fitz.open(pdf_path)
    page = doc[0]
    
    # We want to check drawings around:
    # bbox: (266.33648681640625, 372.186279296875, 362.4560852050781, 378.5629577636719)
    # Let's inspect all drawings (shapes) on the page
    drawings = page.get_drawings()
    print(f"Total drawings found: {len(drawings)}")
    
    for i, draw in enumerate(drawings):
        rect = draw['rect']
        # If the drawing covers our text bbox coordinates
        if rect.x0 <= 270 and rect.x1 >= 350 and rect.y0 <= 375 and rect.y1 >= 375:
            print(f"\nDrawing {i}:")
            print(f"Type: {draw['type']}")
            print(f"Rect: {rect}")
            print(f"Fill color (RGB): {draw['fill']}")
            print(f"Stroke color (RGB): {draw['color']}")

if __name__ == '__main__':
    find_bg_color()

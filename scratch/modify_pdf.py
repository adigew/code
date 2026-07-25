import fitz

def modify_pdf():
    pdf_path = 'figures/overall.drawio.pdf'
    doc = fitz.open(pdf_path)
    page = doc[0]
    
    # Coordinates of the bbox to cover:
    # bbox: (266.33648681640625, 372.186279296875, 362.4560852050781, 378.5629577636719)
    # Origin: (266.33648681640625, 377.3533935546875)
    
    # 1. Draw a white filled rectangle to cover the old text
    bbox = fitz.Rect(266.33648681640625, 372.186279296875, 362.4560852050781, 378.5629577636719)
    page.draw_rect(bbox, color=(1, 1, 1), fill=(1, 1, 1), overlay=True)
    
    # 2. Insert new text at the same origin
    origin = fitz.Point(266.33648681640625, 377.3533935546875)
    page.insert_text(
        origin, 
        "14 Models - Llama-3.2, Qwen-2.5, Phi",
        fontsize=5.70781, 
        fontname="helv", # Helvetica is a standard PDF font visually identical to LiberationSans/Arial
        color=(0, 0, 0)
    )
    
    # Save the document
    doc.save('figures/overall.drawio_temp.pdf')
    doc.close()
    
    # Replace old file with new one
    import os
    os.replace('figures/overall.drawio_temp.pdf', pdf_path)
    print("PDF modified successfully!")
    
    # Verify the text
    doc_new = fitz.open(pdf_path)
    print("--- Verification Text ---")
    print(doc_new[0].get_text())
    doc_new.close()

if __name__ == '__main__':
    modify_pdf()

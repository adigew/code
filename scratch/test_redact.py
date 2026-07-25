import fitz
import os
import subprocess

def test_transparent_redact():
    # Restore original clean PDF
    try:
        subprocess.run(["git", "checkout", "figures/overall.drawio.pdf"], check=True)
        print("Restored original PDF.")
    except Exception as e:
        print(f"Error restoring original PDF: {e}")

    pdf_path = 'figures/overall.drawio.pdf'
    doc = fitz.open(pdf_path)
    page = doc[0]
    
    bbox = fitz.Rect(266.33648681640625, 372.186279296875, 362.4560852050781, 378.5629577636719)
    
    # Add redaction annotation with fill=None (transparent)
    page.add_redact_annot(bbox, fill=None)
    page.apply_redactions()
    
    # Insert new text at the same origin
    origin = fitz.Point(266.33648681640625, 377.3533935546875)
    page.insert_text(
        origin, 
        "14 Models - Llama-3.2, Qwen-2.5, Phi",
        fontsize=5.70781, 
        fontname="helv",
        color=(0, 0, 0)
    )
    
    # Save the document
    temp_path = 'figures/overall_temp.pdf'
    doc.save(temp_path, garbage=4, deflate=True)
    doc.close()
    
    os.replace(temp_path, pdf_path)
    print("PDF modified with transparent redaction.")
    
    # Check text layer
    doc_new = fitz.open(pdf_path)
    print("--- Verification Text Layer ---")
    print(doc_new[0].get_text())
    doc_new.close()

if __name__ == '__main__':
    test_transparent_redact()

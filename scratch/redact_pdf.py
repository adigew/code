import fitz
import os

def redact_and_modify_pdf():
    # Start fresh from a clean version (wait, we already modified the file, so let's checkout the original from Git or just run the redaction on the current one).
    # Since the workspace is a Git repo, let's see if we can restore the file first to have a clean slate.
    try:
        import subprocess
        subprocess.run(["git", "checkout", "figures/overall.drawio.pdf"], check=True)
        print("Restored original PDF from git.")
    except Exception as e:
        print(f"Could not restore from git (maybe not a git repo or not committed): {e}")

    pdf_path = 'figures/overall.drawio.pdf'
    doc = fitz.open(pdf_path)
    page = doc[0]
    
    # Coordinates of the bbox to redact:
    # bbox: (266.33648681640625, 372.186279296875, 362.4560852050781, 378.5629577636719)
    bbox = fitz.Rect(266.33648681640625, 372.186279296875, 362.4560852050781, 378.5629577636719)
    
    # Add redaction annotation (fill with white color to match background)
    page.add_redact_annot(bbox, fill=(1, 1, 1))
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
    
    # Replace old file
    os.replace(temp_path, pdf_path)
    print("PDF redacted and modified successfully!")
    
    # Verify the text layer
    doc_new = fitz.open(pdf_path)
    print("--- Verification Text Layer ---")
    print(doc_new[0].get_text())
    doc_new.close()

if __name__ == '__main__':
    redact_and_modify_pdf()

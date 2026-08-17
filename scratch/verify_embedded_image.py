import zipfile
import io
import os
from PIL import Image

doc_path = "Tez Tanıtım Dökümanı.docx"

if os.path.exists(doc_path):
    print(f"Opening '{doc_path}' to verify embedded image...")
    try:
        with zipfile.ZipFile(doc_path) as z:
            # Get list of PNG media files in the docx
            media_files = [f for f in z.namelist() if f.startswith("word/media/")]
            
            if not media_files:
                print("[-] Error: No media files found in the document!")
                exit(1)
                
            print(f"[+] Found media files: {media_files}")
            
            # Usually image2.png or image1.png is our embedded image
            # Let's inspect all found media files to be thorough
            for mf in media_files:
                data = z.read(mf)
                img = Image.open(io.BytesIO(data))
                w, h = img.size
                aspect_ratio = w / h
                
                print(f"\n--- Checking: {mf} ---")
                print(f"  * File Format: {img.format}")
                print(f"  * Size (Pixels): {w} x {h}")
                print(f"  * Aspect Ratio: {aspect_ratio:.2f} (Target range: 1.00 to 1.33)")
                
                # Check criteria
                is_png = img.format == "PNG"
                is_min_size = w >= 180 and h >= 180
                is_correct_ratio = 1.00 <= aspect_ratio <= 1.3333
                
                print(f"  * Requirement [PNG format]: {'PASSED' if is_png else 'FAILED'}")
                print(f"  * Requirement [Size >= 180x180]: {'PASSED' if is_min_size else 'FAILED'}")
                print(f"  * Requirement [Ratio 1:1 to 4:3]: {'PASSED' if is_correct_ratio else 'FAILED'}")
                
                if is_png and is_min_size and is_correct_ratio:
                    print("[+] VERDICT: THIS IMAGE COMPLIES WITH ALL GUIDELINES!")
                else:
                    print("[-] VERDICT: THIS IMAGE DOES NOT COMPLY!")
                    
    except Exception as e:
        print(f"[-] Error during verification: {e}")
else:
    print(f"[-] Error: '{doc_path}' not found.")

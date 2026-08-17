import docx
from docx.shared import Inches
import os

def generate_announcement_versions():
    src_path = "Tez Savunması Duyurusu.docx"
    if not os.path.exists(src_path):
        print(f"Error: {src_path} not found.")
        return
        
    # --- Version 1: With F1 vs Latency Results Plot (Landscape 4:3) ---
    doc1 = docx.Document(src_path)
    # Add spacing and centered image at the end
    p_img1 = doc1.add_paragraph()
    p_img1.alignment = docx.enum.text.WD_ALIGN_PARAGRAPH.CENTER
    run1 = p_img1.add_run()
    run1.add_picture("figures/latency_vs_f1_4_3.png", width=Inches(4.5))
    doc1.save("Tez Savunması Duyurusu_gorselli_sonuc.docx")
    print("Saved: Tez Savunması Duyurusu_gorselli_sonuc.docx")
    
    # --- Version 2: With Cropped 1:1 Methodology Diagram ---
    doc2 = docx.Document(src_path)
    p_img2 = doc2.add_paragraph()
    p_img2.alignment = docx.enum.text.WD_ALIGN_PARAGRAPH.CENTER
    run2 = p_img2.add_run()
    run2.add_picture("figures/overall_drawio_1_1.png", width=Inches(4.0))
    doc2.save("Tez Savunması Duyurusu_gorselli_metodoloji.docx")
    print("Saved: Tez Savunması Duyurusu_gorselli_metodoloji.docx")

if __name__ == "__main__":
    generate_announcement_versions()

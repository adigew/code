import docx
from docx.shared import Inches
import os

def insert_image_and_save(src_docx, img_path, out_docx, width_inches, p_index=None):
    if not os.path.exists(src_docx):
        print(f"Error: {src_docx} not found.")
        return
    if not os.path.exists(img_path):
        print(f"Error: {img_path} not found.")
        return
        
    doc = docx.Document(src_docx)
    
    if p_index is not None and p_index < len(doc.paragraphs):
        # Insert inside a specific paragraph (like in Tez Tanıtım Dökümanı_final.docx where p18 is the image slot)
        p = doc.paragraphs[p_index]
        p.text = ""
        run = p.add_run()
        run.add_picture(img_path, width=Inches(width_inches))
        p.alignment = docx.enum.text.WD_ALIGN_PARAGRAPH.CENTER
    else:
        # Add a new paragraph at the end (like in Tez Savunması Duyurusu.docx)
        p = doc.add_paragraph()
        p.alignment = docx.enum.text.WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run()
        run.add_picture(img_path, width=Inches(width_inches))
        
    doc.save(out_docx)
    print(f"Saved: {out_docx} (image: {img_path})")

if __name__ == "__main__":
    # 1. Tez Savunması Duyurusu Options
    insert_image_and_save("Tez Savunması Duyurusu.docx", "figures/transformer_architectures.png", "Tez Savunması Duyurusu_mimariler.docx", 4.0)
    insert_image_and_save("Tez Savunması Duyurusu.docx", "figures/vram_vs_latency_zone_4_3.png", "Tez Savunması Duyurusu_vram_latency.docx", 4.5)
    insert_image_and_save("Tez Savunması Duyurusu.docx", "figures/dataset_dashboard_4_3.png", "Tez Savunması Duyurusu_dashboard.docx", 4.5)
    
    # 2. Tez Tanıtım Dökümanı Options (p18 is the image paragraph in our filled template)
    insert_image_and_save("Tez Tanıtım Dökümanı.docx", "figures/transformer_architectures.png", "Tez Tanıtım Dökümanı_mimariler.docx", 4.5, p_index=18)
    insert_image_and_save("Tez Tanıtım Dökümanı.docx", "figures/vram_vs_latency_zone_4_3.png", "Tez Tanıtım Dökümanı_vram_latency.docx", 4.5, p_index=18)
    insert_image_and_save("Tez Tanıtım Dökümanı.docx", "figures/dataset_dashboard_4_3.png", "Tez Tanıtım Dökümanı_dashboard.docx", 4.5, p_index=18)

import zipfile
import xml.etree.ElementTree as ET
import os

doc_path = "Tez Tanıtım Dökümanı_final.docx"

if os.path.exists(doc_path):
    print(f"Reading XML from {doc_path}...")
    with zipfile.ZipFile(doc_path) as z:
        doc_xml = z.read("word/document.xml")
    
    root = ET.fromstring(doc_xml)
    ns = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
    paragraphs = root.findall('.//w:p', ns)
    
    print(f"Total paragraphs: {len(paragraphs)}")
    for idx, p in enumerate(paragraphs):
        text = "".join([t.text for t in p.findall('.//w:t', ns) if t.text])
        drawings = p.findall('.//w:drawing', ns)
        draw_flag = "[CONTAINS IMAGE]" if drawings else ""
        if text.strip() or draw_flag:
            print(f"P{idx}: '{text}' {draw_flag}")
else:
    print(f"Error: {doc_path} not found.")

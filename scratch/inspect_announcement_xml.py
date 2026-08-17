import zipfile
import xml.etree.ElementTree as ET
import os

doc_path = "Tez Savunması Duyurusu.docx"

if os.path.exists(doc_path):
    print(f"Reading XML from {doc_path}...")
    with zipfile.ZipFile(doc_path) as z:
        # Check media files
        media_files = [f for f in z.namelist() if f.startswith("word/media/")]
        print(f"Media files in announcement: {media_files}")
        
        doc_xml = z.read("word/document.xml")
    
    root = ET.fromstring(doc_xml)
    ns = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
    paragraphs = root.findall('.//w:p', ns)
    print(f"Total paragraphs in announcement.xml: {len(paragraphs)}")
    
    for idx, p in enumerate(paragraphs):
        text = "".join([t.text for t in p.findall('.//w:t', ns) if t.text])
        if text.strip():
            print(f"P{idx}: '{text}'")
else:
    print(f"Error: {doc_path} not found.")

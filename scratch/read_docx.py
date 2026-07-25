import zipfile
import xml.etree.ElementTree as ET

def get_docx_text(path):
    with zipfile.ZipFile(path) as docx_zip:
        xml_content = docx_zip.read('word/document.xml')
    root = ET.fromstring(xml_content)
    ns = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
    paragraphs = []
    for p in root.findall('.//w:p', ns):
        text_parts = []
        for r in p.findall('.//w:r', ns):
            t = r.find('.//w:t', ns)
            if t is not None and t.text:
                text_parts.append(t.text)
        if text_parts:
            paragraphs.append("".join(text_parts))
    return paragraphs

if __name__ == "__main__":
    path = r"C:\Users\nesil.bor\Desktop\Folders\master\thesis\code\OLTA-TR.docx"
    paragraphs = get_docx_text(path)
    for j in range(45, 80):
        print(f"[{j}]: {paragraphs[j]}")

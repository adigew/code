import zipfile
import re
import xml.etree.ElementTree as ET

def inspect_pptx(path):
    try:
        with zipfile.ZipFile(path, 'r') as zip_ref:
            slide_files = [name for name in zip_ref.namelist() if re.match(r'ppt/slides/slide\d+\.xml', name)]
            print(f"Number of slides: {len(slide_files)}")
            
            namespaces = {
                'a': 'http://schemas.openxmlformats.org/drawingml/2006/main',
                'p': 'http://schemas.openxmlformats.org/presentationml/2006/main'
            }
            
            for slide_file in sorted(slide_files, key=lambda x: int(re.findall(r'\d+', x)[0])):
                xml_content = zip_ref.read(slide_file)
                root = ET.fromstring(xml_content)
                texts = [el.text for el in root.findall('.//a:t', namespaces) if el.text]
                slide_num = re.findall(r'\d+', slide_file)[0]
                print(f"Slide {slide_num} text snippet (first 10 elements):")
                print(" | ".join(texts[:10]))
                print("-" * 50)
    except Exception as e:
        print(f"Error inspecting pptx: {e}")

if __name__ == "__main__":
    inspect_pptx(r'c:\Users\nesil.bor\Desktop\Folders\master\thesis\code\tez_sunum.pptx')

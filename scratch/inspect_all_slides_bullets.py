from pptx import Presentation
import xml.etree.ElementTree as ET

prs = Presentation("thesis_presentation - Copy.pptx")
for i, slide in enumerate(prs.slides):
    title = slide.shapes.title.text if slide.shapes.title else "No Title"
    print(f"\n[Slide {i+1}] {title} (Layout: {slide.slide_layout.name})")
    for j, s in enumerate(slide.shapes):
        if s.has_text_frame:
            print(f"  Shape {j}: {s.name} ({s.shape_type})")
            for k, p in enumerate(s.text_frame.paragraphs):
                pPr = p._p.get_or_add_pPr()
                # Check if has buChar
                bu_char_el = pPr.find('{http://schemas.openxmlformats.org/drawingml/2006/main}buChar')
                has_bullet = bu_char_el is not None
                bu_char = bu_char_el.get('char') if has_bullet else "None"
                print(f"    P {k}: level={p.level}, text='{p.text[:40]}', has_bullet={has_bullet}, bullet_char='{bu_char}'")

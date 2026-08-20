import collections
import collections.abc
from pptx import Presentation
from pptx.util import Inches, Pt

def inspect_pptx(file_path):
    prs = Presentation(file_path)
    print(f"Inspecting: {file_path}")
    print(f"Total Slides: {len(prs.slides)}")
    print("-" * 50)
    
    for i, slide in enumerate(prs.slides):
        title = slide.shapes.title.text if slide.shapes.title else "No Title"
        print(f"\n[Slide {i+1}] Title: {title}")
        print(f"Layout: {slide.slide_layout.name} (Index: {prs.slide_layouts.index(slide.slide_layout)})")
        
        # Notes
        notes = ""
        try:
            if slide.has_notes_slide and slide.notes_slide.notes_text_frame:
                notes = slide.notes_slide.notes_text_frame.text.strip()
        except:
            pass
        if notes:
            print(f"  Notes (first 100 chars): {notes[:100]}...")
            
        # Shapes
        for shape in slide.shapes:
            shape_type = shape.shape_type
            name = shape.name
            left = shape.left.inches if shape.left else 0
            top = shape.top.inches if shape.top else 0
            width = shape.width.inches if shape.width else 0
            height = shape.height.inches if shape.height else 0
            
            print(f"  Shape: {name} | Type: {shape_type}")
            print(f"    Position: Left={left:.2f}\", Top={top:.2f}\", Width={width:.2f}\", Height={height:.2f}\"")
            
            # If shape has text
            if shape.has_text_frame:
                tf = shape.text_frame
                for paragraph in tf.paragraphs:
                    if paragraph.text.strip():
                        font = paragraph.font
                        font_name = font.name or "Default"
                        font_size = font.size.pt if font.size else "Default"
                        font_bold = font.bold
                        print(f"      Text: \"{paragraph.text[:60]}...\"")
                        print(f"      Font: {font_name} | Size: {font_size} | Bold: {font_bold}")
            
            # If shape is a picture
            if shape_type == 13: # Picture
                # We can't easily get the original filename, but we can dump dimensions
                print(f"    Picture: dimensions {width:.2f}x{height:.2f}")

if __name__ == "__main__":
    inspect_pptx("thesis_presentation - Copy.pptx")

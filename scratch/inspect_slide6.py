from pptx import Presentation
prs = Presentation("thesis_presentation - Copy.pptx")
slide = prs.slides[5]
print("Slide 6 Title:", slide.shapes.title.text)
for i, s in enumerate(slide.shapes):
    if s.has_text_frame:
        print(f"Shape {i}: {s.name} ({s.shape_type})")
        for j, p in enumerate(s.text_frame.paragraphs):
            print(f"  P {j}: level={p.level}, text='{p.text}'")

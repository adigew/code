from pptx import Presentation
prs = Presentation("thesis_presentation.pptx")
for i, s in enumerate(prs.slides):
    title = s.shapes.title.text if s.shapes.title else "No Title"
    print(f"Slide {i+1}: {title}")

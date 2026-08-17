import docx

doc = docx.Document("Tez Tanıtım Dökümanı.docx")

print(f"Total paragraphs: {len(doc.paragraphs)}")
for idx, p in enumerate(doc.paragraphs):
    print(f"P{idx}: '{p.text}' | runs: {len(p.runs)} | inline_shapes: {len(p.paragraph_format.element.xpath('.//w:drawing'))}")

print(f"Total inline shapes: {len(doc.inline_shapes)}")
for idx, shape in enumerate(doc.inline_shapes):
    print(f"Shape {idx}: type={shape.type}, width={shape.width}, height={shape.height}")

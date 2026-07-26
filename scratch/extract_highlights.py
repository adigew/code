import fitz
import os

pdf_path = 'GENERATIVE_LANGUAGE_MODELS_VERSUS_ENCODER_BASED_LANGUAGE_MODELS_FOR_MULTILINGUAL_PHISHING_EMAIL_DETECTION.pdf'
doc = fitz.open(pdf_path)
highlights = []

for page_num in range(len(doc)):
    page = doc[page_num]
    annots = page.annots()
    if annots:
        for annot in annots:
            if annot.type[0] == 8: # Highlight
                rect = annot.rect
                text = page.get_text('text', clip=rect).strip().replace('\n', ' ')
                comment = annot.info.get('content', '')
                highlights.append(f"Page {page_num + 1}: [Text: {text}] [Comment: {comment}]")

os.makedirs('scratch', exist_ok=True)
with open('scratch/pdf_highlights.txt', 'w', encoding='utf-8') as f:
    f.write('\n'.join(highlights))

print(f"Extracted {len(highlights)} highlights.")

import docx

doc = docx.Document("Tez Tanıtım Dökümanı.docx")

print("--- PARAGRAPH RUNS ---")
for idx, p in enumerate(doc.paragraphs):
    if p.text.strip():
        print(f"P{idx}: '{p.text}'")
        for r_idx, run in enumerate(p.runs):
            print(f"  Run {r_idx}: '{run.text}' (bold={run.bold}, italic={run.italic})")

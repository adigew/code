import docx

doc = docx.Document("Tez Tanıtım Dökümanı.docx")

print("--- PARAGRAPHS ---")
for idx, p in enumerate(doc.paragraphs):
    if p.text.strip():
        print(f"P{idx}: {p.text}")

print("\n--- TABLES ---")
for t_idx, table in enumerate(doc.tables):
    print(f"Table {t_idx}:")
    for r_idx, row in enumerate(table.rows):
        row_text = []
        for c_idx, cell in enumerate(row.cells):
            # To avoid printing merged cells multiple times, we can print cell address
            row_text.append(f"C{c_idx}: '{cell.text.strip()}'")
        print(f"  Row {r_idx}: " + " | ".join(row_text))

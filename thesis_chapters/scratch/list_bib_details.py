import re

bib_path = r"c:\Users\nesil.bor\Desktop\Folders\master\thesis\code\thesis_chapters\thesis.bib"

with open(bib_path, "r", encoding="utf-8") as f:
    text = f.read()

# Pattern to capture type, key, and body
entries = re.split(r'\n@', text)

print(f"Total blocks split: {len(entries)}")

for idx, block in enumerate(entries):
    if not block.strip():
        continue
    header = block.split('\n')[0]
    m = re.match(r'(\w+)\s*\{\s*([^,]+),', block)
    if m:
        etype, ekey = m.group(1), m.group(2)
        # title
        tm = re.search(r'title\s*=\s*[\{"]([^}"]+)[\}"]', block, re.IGNORECASE)
        title = tm.group(1) if tm else "N/A"
        # booktitle or journal
        bm = re.search(r'(booktitle|journal)\s*=\s*[\{"]([^}"]+)[\}"]', block, re.IGNORECASE)
        venue = bm.group(2) if bm else ("arXiv/Misc" if ("arxiv" in block.lower() or etype.lower()=="misc") else "Other")
        print(f"[{idx+1}] {ekey} | {etype} | Venue: {venue} | Title: {title[:60]}")

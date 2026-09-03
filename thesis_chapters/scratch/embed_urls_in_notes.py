import re

bib_path = r"c:\Users\nesil.bor\Desktop\Folders\master\thesis\code\thesis_chapters\thesis.bib"

with open(bib_path, "r", encoding="utf-8") as f:
    text = f.read()

entries = re.split(r'\n@', text)
new_entries = []

for idx, block in enumerate(entries):
    if not block.strip():
        continue
    
    prefix = "" if idx == 0 and not text.startswith("@") else "@"
    full_block = prefix + block
    
    m = re.match(r'@(\w+)\s*\{\s*([^,]+),\s*(.*)', full_block, re.DOTALL)
    if not m:
        new_entries.append(full_block)
        continue
        
    etype, key, body = m.group(1), m.group(2), m.group(3)
    
    url_m = re.search(r'url\s*=\s*[\{"]([^}"]+)[\}"]', body, re.IGNORECASE)
    url_val = url_m.group(1).strip() if url_m else None
    
    if url_val:
        note_m = re.search(r'note\s*=\s*[\{"]([^}"]+)[\}"]', body, re.IGNORECASE)
        note_val = note_m.group(1).strip() if note_m else ""
        
        if r'\url' not in note_val:
            if note_val:
                new_note_str = f"note = {{Available: \\url{{{url_val}}} [{note_val}]}}"
            else:
                new_note_str = f"note = {{Available: \\url{{{url_val}}}}}"
                
            if note_m:
                # replace existing note line
                body = body[:note_m.start()] + new_note_str + body[note_m.end():]
            else:
                # add note line before closing brace
                last_brace = body.rfind('}')
                if last_brace != -1:
                    body = body[:last_brace].rstrip() + f",\n  {new_note_str}\n}}"
    
    new_entries.append(f"@{etype}{{{key},\n  {body.lstrip()}")

with open(bib_path, "w", encoding="utf-8") as f:
    f.write("\n\n".join(new_entries))

print("Successfully updated thesis.bib so all URLs are embedded inside note = {Available: \\url{...}}.")

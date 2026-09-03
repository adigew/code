import re
import json

bib_path = r"c:\Users\nesil.bor\Desktop\Folders\master\thesis\code\thesis_chapters\thesis.bib"

with open(bib_path, "r", encoding="utf-8") as f:
    text = f.read()

# Find all bib entries
entries = re.findall(r'@(\w+)\s*\{\s*([^,]+),([^@]+)', text)

misc_or_arxiv = []

for entry_type, key, body in entries:
    key = key.strip()
    is_arxiv = 'arxiv' in body.lower() or 'eprint' in body.lower()
    is_misc = entry_type.lower() == 'misc'
    
    # Extract title, author, year
    title_m = re.search(r'title\s*=\s*[\{"]([^}"]+)[\}"]', body, re.IGNORECASE)
    author_m = re.search(r'author\s*=\s*[\{"]([^}"]+)[\}"]', body, re.IGNORECASE)
    year_m = re.search(r'year\s*=\s*[\{"]([^}"]+)[\}"]', body, re.IGNORECASE)
    
    title = title_m.group(1) if title_m else ""
    author = author_m.group(1) if author_m else ""
    year = year_m.group(1) if year_m else ""
    
    if is_misc or is_arxiv or entry_type.lower() == 'article':
        misc_or_arxiv.append({
            "key": key,
            "type": entry_type,
            "title": title,
            "author": author,
            "year": year,
            "is_arxiv": is_arxiv
        })

print(f"Total entries found: {len(entries)}")
print(f"Candidates for published venue check: {len(misc_or_arxiv)}")

with open("scratch/candidates.json", "w", encoding="utf-8") as f:
    json.dump(misc_or_arxiv, f, indent=2, ensure_ascii=False)

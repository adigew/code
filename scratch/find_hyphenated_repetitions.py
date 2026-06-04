import os
import re

base_dir = r"c:\Users\nesil.bor\Desktop\Folders\master\thesis\code\thesis_chapters"

# Match any word followed by a hyphen and the same word (e.g., end-to-end, word-word, token-token, etc.)
# We allow an optional middle word like "by", "for", "to"
pattern = re.compile(r"\b(\w+)(?:-\w+)?-\1\b", re.IGNORECASE)

for filename in os.listdir(base_dir):
    if not filename.endswith(".tex"):
        continue
    filepath = os.path.join(base_dir, filename)
    with open(filepath, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    for idx, line in enumerate(lines):
        line_num = idx + 1
        matches = pattern.finditer(line)
        for match in matches:
            print(f"[{filename}] Line {line_num}: {match.group(0)} -> {line.strip()}")

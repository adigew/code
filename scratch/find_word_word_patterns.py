import os
import re

base_dir = r"c:\Users\nesil.bor\Desktop\Folders\master\thesis\code\thesis_chapters"

# Pattern to search for repeated words with a preposition/hyphen in between (e.g., word-for-word, token-by-token, etc.)
pattern = re.compile(r"\b(\w+)[-\s]+(?:by|for|to)[-\s]+\1\b", re.IGNORECASE)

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

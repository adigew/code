import os
import re

base_dir = r"c:\Users\nesil.bor\Desktop\Folders\master\thesis\code\thesis_chapters"

for filename in os.listdir(base_dir):
    if not filename.endswith(".tex"):
        continue
    filepath = os.path.join(base_dir, filename)
    with open(filepath, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    for idx, line in enumerate(lines):
        line_num = idx + 1
        # Find capitalized words starting with Encoder or Decoder
        matches = re.finditer(r"\b(Encoder|Decoder)[a-zA-Z-]*\b", line)
        for match in matches:
            matched_text = match.group(0)
            print(f"[{filename}] Line {line_num}: {matched_text} -> {line.strip()}")

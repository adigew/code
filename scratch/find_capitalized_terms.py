import os
import re

base_dir = r"c:\Users\nesil.bor\Desktop\Folders\master\thesis\code\thesis_chapters"
terms = [r"encoder-only", r"decoder-only"]

for filename in os.listdir(base_dir):
    if not filename.endswith(".tex"):
        continue
    filepath = os.path.join(base_dir, filename)
    with open(filepath, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    for idx, line in enumerate(lines):
        line_num = idx + 1
        # Find matches with any capitalization
        matches = re.finditer(r"\b(encoder|decoder)-only\b", line, re.IGNORECASE)
        for match in matches:
            matched_text = match.group(0)
            # If it has any uppercase letter
            if any(c.isupper() for c in matched_text):
                print(f"[{filename}] Line {line_num}: {matched_text} -> {line.strip()}")

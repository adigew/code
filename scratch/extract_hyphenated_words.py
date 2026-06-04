import os
import re

base_dir = r"c:\Users\nesil.bor\Desktop\Folders\master\thesis\code\thesis_chapters"

# Regex for finding words joined by hyphens, ignoring latex commands (starts with backslash)
pattern = re.compile(r"\b[a-zA-Z0-9]+-[a-zA-Z0-9]+(?:-[a-zA-Z0-9]+)*\b")

hyphenated_terms = []

for filename in os.listdir(base_dir):
    if not filename.endswith(".tex"):
        continue
    filepath = os.path.join(base_dir, filename)
    with open(filepath, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    for idx, line in enumerate(lines):
        line_num = idx + 1
        # Skip comments
        if line.strip().startswith("%"):
            continue
        matches = pattern.finditer(line)
        for match in matches:
            term = match.group(0)
            context = line.strip()
            hyphenated_terms.append((filename, line_num, term, context))

# Print unique terms and count to console safely (ASCII-only check)
from collections import Counter
term_counts = Counter([t[2] for t in hyphenated_terms if t[2].isascii()])
print("TOP HYPHENATED TERMS:")
for term, count in term_counts.most_common(50):
    print(f"  {term}: {count}")

# Write details to file in utf-8
output_path = r"c:\Users\nesil.bor\Desktop\Folders\master\thesis\code\scratch\hyphenated_occurrences.txt"
with open(output_path, 'w', encoding='utf-8') as out_f:
    for filename, line_num, term, context in hyphenated_terms:
        out_f.write(f"[{filename}] Line {line_num}: {term} -> {context}\n")

print(f"\nWritten details to {output_path}")

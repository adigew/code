import re
import os

files = [
    'thesis_chapters/thesis.tex',
    'thesis_chapters/chapter1.tex',
    'thesis_chapters/chapter2.tex',
    'thesis_chapters/chapter3.tex',
    'thesis_chapters/chapter4.tex',
    'thesis_chapters/chapter5.tex'
]

quote_chars = ["'", '"', '‘', '’', '“', '”', '`']

output_lines = []

for file_path in files:
    if not os.path.exists(file_path):
        output_lines.append(f"File not found: {file_path}\n")
        continue
    
    output_lines.append(f"=== File: {file_path} ===")
    with open(file_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()
        
    for i, line in enumerate(lines, 1):
        clean_line = line.strip()
        if clean_line.startswith('%'):
            continue
        
        matches = []
        for char in quote_chars:
            if char in line:
                matches.append(char)
                
        if matches:
            output_lines.append(f"  Line {i} (contains {matches}): {clean_line}")
    output_lines.append("")

with open('scratch/all_quote_instances.txt', 'w', encoding='utf-8') as out_f:
    out_f.write('\n'.join(output_lines))

print("Done! Output written to scratch/all_quote_instances.txt")

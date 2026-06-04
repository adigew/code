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

print("Scanning files for quotation marks and apostrophes...\n")

for file_path in files:
    if not os.path.exists(file_path):
        print(f"File not found: {file_path}")
        continue
    
    print(f"=== File: {file_path} ===")
    with open(file_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()
        
    for i, line in enumerate(lines, 1):
        # We want to find quotation patterns
        # Standard latex quotes: `` and ''
        # Straight quotes: " or '
        # Curly quotes: ‘, ’, “, ”
        # Backtick: `
        matches = []
        for char in quote_chars:
            if char in line:
                matches.append(char)
        
        if matches:
            # Let's print the line if it contains these characters, but filter out common LaTeX commands or comments
            clean_line = line.strip()
            if clean_line.startswith('%'):
                continue
            
            # Print context
            print(f"  Line {i}: {clean_line}")
    print()

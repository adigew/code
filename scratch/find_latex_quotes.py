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

# We want to find patterns of quoted phrases:
# 1. ``some text''
# 2. `some text'
# 3. "some text"
# 4. “some text”
# 5. ‘some text’

# Regex patterns:
latex_double_quote_re = re.compile(r'``([^`\']+)(?:\'\')')
latex_single_quote_re = re.compile(r'`([^`\']+)[\']')
straight_double_quote_re = re.compile(r'"([^"]+)"')
curly_double_quote_re = re.compile(r'“([^”]+)”')
curly_single_quote_re = re.compile(r'‘([^’]+)’')

print("Searching for quoted phrases across the thesis files...\n")

for file_path in files:
    if not os.path.exists(file_path):
        continue
    
    print(f"=== File: {file_path} ===")
    with open(file_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()
        
    for i, line in enumerate(lines, 1):
        clean_line = line.strip()
        if clean_line.startswith('%'):
            continue
            
        # Check patterns
        matches = []
        
        # 1. LaTeX double quotes
        for m in latex_double_quote_re.finditer(line):
            matches.append(f"LaTeX Double: {m.group(0)}")
            
        # 2. LaTeX single quotes
        for m in latex_single_quote_re.finditer(line):
            matches.append(f"LaTeX Single: {m.group(0)}")
            
        # 3. Straight double quotes
        for m in straight_double_quote_re.finditer(line):
            matches.append(f"Straight Double: {m.group(0)}")
            
        # 4. Curly double quotes
        for m in curly_double_quote_re.finditer(line):
            matches.append(f"Curly Double: {m.group(0)}")
            
        # 5. Curly single quotes
        for m in curly_single_quote_re.finditer(line):
            matches.append(f"Curly Single: {m.group(0)}")
            
        # Also check for any standalone straight double quotes or curly quotes
        if '"' in line and not matches:
            matches.append(f"Standalone straight double quote: \"")
        if '“' in line or '”' in line:
            matches.append(f"Curly double quote character present")
        if '‘' in line:
            matches.append(f"Curly single open quote present")
            
        if matches:
            print(f"  Line {i}: {clean_line}")
            print(f"    Matches: {matches}")
    print()

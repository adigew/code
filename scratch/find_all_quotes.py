import re
import os

chapter_files = [
    "thesis.tex",
    "chapter1.tex",
    "chapter2.tex",
    "chapter3.tex",
    "chapter4.tex",
    "chapter5.tex"
]

base_dir = r"c:\Users\nesil.bor\Desktop\Folders\master\thesis\code\thesis_chapters"

for filename in chapter_files:
    filepath = os.path.join(base_dir, filename)
    if not os.path.exists(filepath):
        print(f"File not found: {filepath}")
        continue
    
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    print(f"\n==================== {filename} ====================")
    
    # 1. Find latex quotes ``...''
    latex_quotes = re.finditer(r'``([^`]*)' + "''", content)
    # 2. Find standard quotes "..."
    std_quotes = re.finditer(r'"([^"]*)"', content)
    # 3. Find \textit{...}
    textit_instances = re.finditer(r'\\textit\{([^{}]+)\}', content)
    
    # Find lines for latex quotes
    for match in latex_quotes:
        line_num = content.count('\n', 0, match.start()) + 1
        print(f"[LaTeX Quote] Line {line_num}: {match.group(0)}")
        
    for match in std_quotes:
        line_num = content.count('\n', 0, match.start()) + 1
        print(f"[Std Quote] Line {line_num}: {match.group(0)}")
        
    for match in textit_instances:
        line_num = content.count('\n', 0, match.start()) + 1
        print(f"[Italic] Line {line_num}: {match.group(0)}")

import re
import os

def find_quotes(text):
    # Match standard quotes "..."
    std_quotes = re.findall(r'"([^"]*)"', text)
    # Match LaTeX quotes ``...''
    latex_quotes = re.findall(r'``([^`]*)' + "''", text)
    # Match single quotes `...'
    single_quotes = re.findall(r"`([^']*)'", text)
    
    return std_quotes + latex_quotes + single_quotes

base_path = r'c:\Users\nesil.bor\Desktop\Folders\master\thesis\code\thesis_chapters'
files = ['chapter1.tex', 'chapter2.tex', 'chapter3.tex', 'chapter4.tex', 'chapter5.tex']

all_found = {}

for f in files:
    path = os.path.join(base_path, f)
    if os.path.exists(path):
        with open(path, 'r', encoding='utf-8') as file:
            content = file.read()
            quotes = find_quotes(content)
            if quotes:
                all_found[f] = list(set(quotes)) # unique quotes per file

for f, quotes in all_found.items():
    print(f"--- {f} ---")
    for q in sorted(quotes):
        print(f"- {q}")

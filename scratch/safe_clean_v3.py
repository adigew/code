import re
import os

def safe_clean(line):
    # Skip if it's a structural command or list item
    if any(line.strip().startswith(cmd) for cmd in ['\\chapter', '\\section', '\\subsection', '\\subsubsection', '\\item', '\\begin', '\\end', '\\caption', '\\label']):
        return line
    
    # Remove \textbf, \textit, \emph but keep the content
    # Handle multiple occurrences in one line
    line = re.sub(r'\\textbf\{([^{}]*)\}', r'\1', line)
    line = re.sub(r'\\textit\{([^{}]*)\}', r'\1', line)
    line = re.sub(r'\\emph\{([^{}]*)\}', r'\1', line)
    
    return line

files = ['chapter1.tex', 'chapter2.tex', 'chapter3.tex', 'chapter4.tex', 'chapter5.tex']
base_path = r'c:\Users\nesil.bor\Desktop\Folders\master\thesis\code\thesis_chapters'

for f in files:
    path = os.path.join(base_path, f)
    if os.path.exists(path):
        print(f"Cleaning {f}...")
        with open(path, 'r', encoding='utf-8') as file:
            lines = file.readlines()
        
        cleaned_lines = [safe_clean(l) for l in lines]
        
        with open(path, 'w', encoding='utf-8') as file:
            file.writelines(cleaned_lines)

print("Formatting cleanup complete.")

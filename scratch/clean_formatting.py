import re
import os

def clean_latex_formatting(content):
    # Regex to find environments we want to protect (itemize, enumerate, figures, tables)
    protected_envs = ['itemize', 'enumerate', 'figure', 'table', 'description']
    
    # Placeholder for protected content
    protected_blocks = []
    
    def protect(match):
        protected_blocks.append(match.group(0))
        return f"PROTECTED_BLOCK_{len(protected_blocks)-1}"

    # 1. Protect specific environments
    for env in protected_envs:
        pattern = re.compile(r'\\begin\{' + env + r'\}.*?\\end\{' + env + r'\}', re.DOTALL)
        content = pattern.sub(protect, content)

    # 2. Protect titles (chapter, section, subsection, etc.) and captions
    title_patterns = [r'\\chapter\{.*?\}', r'\\section\{.*?\}', r'\\subsection\{.*?\}', r'\\subsubsection\{.*?\}', r'\\caption\{.*?\}']
    for p in title_patterns:
        pattern = re.compile(p, re.DOTALL)
        content = pattern.sub(protect, content)

    # 3. Remove \textbf and \textit from the rest
    # Regex for \textbf{text} or \textit{text}
    # Using a non-greedy approach for simple cases. Note: doesn't handle nested {} perfectly but usually enough for thesis text.
    content = re.sub(r'\\textbf\{([^{}]*)\}', r'\1', content)
    content = re.sub(r'\\textit\{([^{}]*)\}', r'\1', content)
    content = re.sub(r'\\emph\{([^{}]*)\}', r'\1', content)

    # 4. Restore protected blocks
    for i, block in enumerate(protected_blocks):
        content = content.replace(f"PROTECTED_BLOCK_{i}", block)
        
    return content

files = ['chapter1.tex', 'chapter2.tex', 'chapter3.tex', 'chapter4.tex', 'chapter5.tex']
base_path = r'c:\Users\nesil.bor\Desktop\Folders\master\thesis\code\thesis_chapters'

for f in files:
    path = os.path.join(base_path, f)
    if os.path.exists(path):
        print(f"Processing {f}...")
        with open(path, 'r', encoding='utf-8') as file:
            data = file.read()
        
        cleaned_data = clean_latex_formatting(data)
        
        with open(path, 'w', encoding='utf-8') as file:
            file.write(cleaned_data)
        print(f"Done with {f}")

import re
import os

def clean_latex_formatting_v2(content):
    # This version uses a more robust replacement strategy to avoid duplication and suffix issues
    protected_envs = ['itemize', 'enumerate', 'figure', 'table', 'description']
    
    # Use a unique placeholder that won't be partially matched
    placeholder_prefix = "UNIQUE_TEX_BLOCK_PLACEHOLDER_XYZ_"
    protected_blocks = {}
    
    def protect(match):
        idx = len(protected_blocks)
        key = f"{placeholder_prefix}{idx}END"
        protected_blocks[key] = match.group(0)
        return key

    # 1. Protect titles (chapter, section, subsection, etc.) and captions FIRST
    # These are usually single lines or short blocks
    title_patterns = [r'\\chapter\{.*?\}', r'\\section\{.*?\}', r'\\subsection\{.*?\}', r'\\subsubsection\{.*?\}', r'\\caption\{.*?\}']
    for p in title_patterns:
        pattern = re.compile(p, re.DOTALL)
        content = pattern.sub(protect, content)

    # 2. Protect environments
    for env in protected_envs:
        pattern = re.compile(r'\\begin\{' + env + r'\}.*?\\end\{' + env + r'\}', re.DOTALL)
        content = pattern.sub(protect, content)

    # 3. Remove \textbf, \textit, \emph from the rest
    # Handle simple cases (no nested braces for now to be safe)
    content = re.sub(r'\\textbf\{([^{}]*)\}', r'\1', content)
    content = re.sub(r'\\textit\{([^{}]*)\}', r'\1', content)
    content = re.sub(r'\\emph\{([^{}]*)\}', r'\1', content)

    # 4. Restore protected blocks in REVERSE order to handle any potential nesting issues
    # but actually keys are unique so order doesn't strictly matter as much now
    for key in reversed(list(protected_blocks.keys())):
        content = content.replace(key, protected_blocks[key])
        
    return content

files = ['chapter1.tex', 'chapter2.tex', 'chapter3.tex', 'chapter4.tex', 'chapter5.tex']
base_path = r'c:\Users\nesil.bor\Desktop\Folders\master\thesis\code\thesis_chapters'

for f in files:
    path = os.path.join(base_path, f)
    if os.path.exists(path):
        # We need to restore the original first because the previous run corrupted them
        # Wait, I don't have the originals. I have to fix the corrupted ones.
        # Actually, the corruption was just adding numbers after blocks and duplications due to .replace()
        # I'll try to find a way to fix it.
        pass

# I'll use a specific fix for the previous corruption if possible, or just re-run a better logic.
# Wait, I'll check the current state of chapter3.tex again to see if I can revert or fix.

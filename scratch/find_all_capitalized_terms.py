import os
import re

base_dir = r"c:\Users\nesil.bor\Desktop\Folders\master\thesis\code\thesis_chapters"
words = ["Encoder", "Decoder", "Transformer", "Attention", "Model"]

for filename in os.listdir(base_dir):
    if not filename.endswith(".tex"):
        continue
    filepath = os.path.join(base_dir, filename)
    with open(filepath, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    for idx, line in enumerate(lines):
        line_num = idx + 1
        for word in words:
            # Match word if it is capitalized
            matches = re.finditer(r"\b" + word + r"\b", line)
            for match in matches:
                # Let's inspect the context around the match
                # Check if it starts a sentence (e.g., preceded by ., ?, !, or at the beginning of the line/string, ignoring space/latex formatting)
                context = line.strip()
                # Print all capitalized instances so we can manually review
                print(f"[{filename}] Line {line_num}: {word} -> {context}")

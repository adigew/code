with open(r"c:\Users\nesil.bor\Desktop\Folders\master\thesis\code\thesis_chapters\chapter4.tex", "r", encoding="utf-8", errors="ignore") as f:
    lines = f.readlines()

in_table = False
for idx, line in enumerate(lines):
    if "begin{table}" in line:
        in_table = True
        print(f"--- Table starts at line {idx+1} ---")
    if in_table:
        if "distil" in line.lower() or "bert" in line.lower() or "tabi" in line.lower() or "sind" in line.lower():
            print(f"Line {idx+1}: {line.strip()}")
    if "end{table}" in line:
        in_table = False

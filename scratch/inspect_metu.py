with open(r"c:\Users\nesil.bor\Desktop\Folders\master\thesis\code\thesis_chapters\metu.cls", "r", encoding="utf-8", errors="ignore") as f:
    lines = f.readlines()

for idx in range(739, min(len(lines), 800)):
    print(f"Line {idx+1}: {lines[idx]}", end="")

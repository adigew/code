import os

directory = r"c:\Users\nesil.bor\Desktop\Folders\master\thesis\code\thesis_chapters"
keywords = ["ValidationSet", "GeneralTestSet", "legitimate", "phishing", "Validation Set", "Test Set"]

results = []
for root, _, files in os.walk(directory):
    for file in files:
        if file.endswith(".tex"):
            filepath = os.path.join(root, file)
            with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
                lines = f.readlines()
            for idx, line in enumerate(lines):
                if any(kw.lower() in line.lower() for kw in keywords):
                    results.append(f"File: {file}, Line: {idx+1}: {line.strip()}")

with open(r"c:\Users\nesil.bor\Desktop\Folders\master\thesis\code\scratch\search_results.txt", "w", encoding="utf-8") as out:
    out.write("\n".join(results))

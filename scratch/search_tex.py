import os

directory = r"c:\Users\nesil.bor\Desktop\Folders\master\thesis\code\thesis_chapters"
keywords = ["GPT", "DeepSeek", "Gemini", "GPT-OSS", "120B"]

for root, _, files in os.walk(directory):
    for file in files:
        if file.endswith(".tex"):
            filepath = os.path.join(root, file)
            with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
                lines = f.readlines()
            for idx, line in enumerate(lines):
                if any(kw in line for kw in keywords):
                    print(f"File: {file}, Line: {idx+1}: {line.strip()}")

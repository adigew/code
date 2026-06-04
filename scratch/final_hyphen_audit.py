import os
import re

base_dir = r"c:\Users\nesil.bor\Desktop\Folders\master\thesis\code\thesis_chapters"

# Match any word containing one or more hyphens
# We ignore lines starting with % (LaTeX comments)
pattern = re.compile(r"\b[a-zA-Z0-9]+-[a-zA-Z0-9]+(?:-[a-zA-Z0-9]+)*\b")

occurrences = {}

for filename in os.listdir(base_dir):
    if not filename.endswith(".tex") or filename == "thesis.bib":
        continue
    filepath = os.path.join(base_dir, filename)
    with open(filepath, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    for idx, line in enumerate(lines):
        line_num = idx + 1
        if line.strip().startswith("%"):
            continue
        matches = pattern.findall(line)
        for match in matches:
            # Skip standard abbreviations or LaTeX commands
            if match.startswith("\\") or match.startswith("ref{") or match.startswith("cite{"):
                continue
            if match not in occurrences:
                occurrences[match] = []
            occurrences[match].append((filename, line_num, line.strip()))

# Sort unique terms alphabetically
sorted_terms = sorted(occurrences.keys())

# Save report to a file
output_path = r"c:\Users\nesil.bor\Desktop\Folders\master\thesis\code\scratch\all_hyphenated_check.txt"
with open(output_path, 'w', encoding='utf-8') as f:
    f.write(f"Found {len(sorted_terms)} unique hyphenated terms in the thesis chapters:\n\n")
    for term in sorted_terms:
        f.write(f"=== {term} (occurs {len(occurrences[term])} times) ===\n")
        for filename, line_num, context in occurrences[term]:
            f.write(f"  [{filename}:{line_num}] {context}\n")
        f.write("\n")

print(f"Report written to {output_path}. Total unique terms: {len(sorted_terms)}")

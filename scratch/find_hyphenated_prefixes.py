import re

filepath = r"c:\Users\nesil.bor\Desktop\Folders\master\thesis\code\scratch\hyphenated_occurrences.txt"

prefixes = ["bi", "multi", "sub", "co", "cross", "hyper", "inter", "intra", "post", "pre"]

with open(filepath, 'r', encoding='utf-8') as f:
    lines = f.readlines()

for line in lines:
    line = line.strip()
    for prefix in prefixes:
        # Match pattern where term starts with the prefix followed by a hyphen
        match = re.search(r":\s+(" + prefix + r"-[a-zA-Z0-9]+)", line, re.IGNORECASE)
        if match:
            print(line)
            break

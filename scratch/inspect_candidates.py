import re

filepath = r"c:\Users\nesil.bor\Desktop\Folders\master\thesis\code\scratch\hyphenated_occurrences.txt"

# Let's inspect terms that look like they might be incorrect or redundant
# We'll read all lines and look for specific patterns:
# - pre-trained, pre-training (can be pretrained, pretraining)
# - out-of-the-box (should be out of the box if used as adverbial)
# - deep-learning (should be deep learning)
# - machine-learning (should be machine learning)
# - false-positive, false-negative (should be false positive/negative unless adjective)
# - real-time, real-world (should be real time/world unless adjective)
# - zero-shot, few-shot (should be zero shot/few shot unless adjective)

with open(filepath, 'r', encoding='utf-8') as f:
    lines = f.readlines()

for line in lines:
    line = line.strip()
    # Check for specific candidate words
    if any(word in line.lower() for word in [
        "pre-train", "out-of-the-box", "deep-learning", "machine-learning",
        "false-positive", "false-negative", "real-time", "real-world", "zero-shot", "few-shot"
    ]):
        print(line)

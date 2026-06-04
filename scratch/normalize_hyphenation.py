import os
import re

base_dir = r"c:\Users\nesil.bor\Desktop\Folders\master\thesis\code\thesis_chapters"

replacements = [
    # 1. pre-trained -> pretrained (case-insensitive)
    (r"\bpre-trained\b", "pretrained"),
    (r"\bPre-trained\b", "Pretrained"),
    (r"\bPRE-TRAINED\b", "PRETRAINED"),
    # 2. pre-training -> pretraining
    (r"\bpre-training\b", "pretraining"),
    (r"\bPre-training\b", "Pretraining"),
    (r"\bPRE-TRAINING\b", "PRETRAINING"),
    # 3. un-tuned -> untuned
    (r"\bun-tuned\b", "untuned"),
    (r"\bUn-tuned\b", "Untuned"),
    # 4. out-of-the-box -> out of the box
    (r"\bout-of-the-box\b", "out of the box"),
    # 5. in real-time -> in real time
    (r"\bin real-time\b", "in real time"),
    # 6. user decision-making -> user decision making
    (r"\buser decision-making\b", "user decision making"),
    # 7. binary decision-making -> binary decision making
    (r"\bbinary decision-making\b", "binary decision making"),
    # 8. under-protected -> underprotected
    (r"\bunder-protected\b", "underprotected"),
    # 9. non-verbal -> nonverbal
    (r"\bnon-verbal\b", "nonverbal"),
]

for filename in os.listdir(base_dir):
    if not filename.endswith(".tex"):
        continue
    filepath = os.path.join(base_dir, filename)
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    new_content = content
    for pattern, replacement in replacements:
        new_content, count = re.subn(pattern, replacement, new_content)
        if count > 0:
            print(f"[{filename}] Replaced {pattern} with {replacement} {count} times")

    if new_content != content:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(new_content)

import os
from PIL import Image

additional_candidates = [
    "figures/dataset_dashboard.png",
    "figures/transformer_architectures.png",
    "figures/lora_architecture.png",
    "figures/vram_vs_latency_zone.png",
    "figures/olta_tr_phishing_principles.png"
]

for img_path in additional_candidates:
    if os.path.exists(img_path):
        with Image.open(img_path) as img:
            w, h = img.size
            ratio = w / h
            print(f"{img_path}: size={img.size}, aspect_ratio={ratio:.2f}")
    else:
        print(f"{img_path} not found.")

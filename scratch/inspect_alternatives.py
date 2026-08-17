import os
from PIL import Image

candidates = [
    "figures/qlora_pipeline_last.png",
    "figures/vram_vs_latency_zone.png",
    "figures/latency_vs_f1_4_3.png",
    "figures/combined_xai_comparison.png"
]

for img_path in candidates:
    if os.path.exists(img_path):
        with Image.open(img_path) as img:
            w, h = img.size
            ratio = w / h
            print(f"{img_path}: size={img.size}, aspect_ratio={ratio:.2f}")
    else:
        print(f"{img_path} not found.")

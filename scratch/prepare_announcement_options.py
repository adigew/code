from PIL import Image
import os

def pad_to_4_3(img_path, out_path):
    if os.path.exists(img_path):
        with Image.open(img_path) as img:
            w, h = img.size
            # 4:3 requires new_h = w * 3 / 4 (if wide) or new_w = h * 4 / 3 (if tall)
            ratio = w / h
            if ratio > 4/3:
                # Too wide: pad top/bottom
                new_h = int(w * 3 / 4)
                new_img = Image.new("RGBA", (w, new_h), (255, 255, 255, 255))
                y_offset = (new_h - h) // 2
                new_img.paste(img, (0, y_offset))
            else:
                # Too tall: pad left/right
                new_w = int(h * 4 / 3)
                new_img = Image.new("RGBA", (new_w, h), (255, 255, 255, 255))
                x_offset = (new_w - w) // 2
                new_img.paste(img, (x_offset, 0))
            
            new_img.convert("RGB").save(out_path, "PNG")
            print(f"Padded {img_path} to 4:3 at {out_path} ({new_img.size})")
    else:
        print(f"Error: {img_path} not found.")

if __name__ == "__main__":
    pad_to_4_3("figures/vram_vs_latency_zone.png", "figures/vram_vs_latency_zone_4_3.png")
    pad_to_4_3("figures/dataset_dashboard.png", "figures/dataset_dashboard_4_3.png")

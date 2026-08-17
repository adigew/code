from PIL import Image
import os

img_path = r"figures/latency_vs_f1.png"
out_path = r"figures/latency_vs_f1_4_3.png"

if os.path.exists(img_path):
    with Image.open(img_path) as img:
        w, h = img.size
        # Target 4:3 aspect ratio
        # w / new_h = 4/3 => new_h = w * 3/4
        new_h = int(w * 3 / 4)
        
        # Create a new white image with the target dimensions
        new_img = Image.new("RGBA", (w, new_h), (255, 255, 255, 255))
        
        # Paste the original image in the center
        y_offset = (new_h - h) // 2
        new_img.paste(img, (0, y_offset))
        
        # Save as PNG
        new_img.convert("RGB").save(out_path, "PNG")
        print(f"Successfully created 4:3 image: {out_path} ({w}x{new_h})")
else:
    print(f"Error: {img_path} not found.")

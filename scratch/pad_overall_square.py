from PIL import Image
import os

img_path = "figures/overall_drawio.png"
out_path = "figures/overall_drawio_1_1.png"

if os.path.exists(img_path):
    with Image.open(img_path) as img:
        # 1. Content boundaries we found: (78, 111, 1920, 3258)
        cropped_img = img.crop((78, 111, 1920, 3258))
        w, h = cropped_img.size
        
        # 2. To make it 1:1, the target width and height must be equal to the height (h = 3147)
        target_dim = h
        
        # Create a new white image of target_dim x target_dim
        new_img = Image.new("RGBA", (target_dim, target_dim), (255, 255, 255, 255))
        
        # Paste the cropped image in the center horizontally
        x_offset = (target_dim - w) // 2
        new_img.paste(cropped_img, (x_offset, 0))
        
        # Convert and save as PNG
        new_img.convert("RGB").save(out_path, "PNG")
        print(f"Successfully created 1:1 square image: {out_path} ({target_dim}x{target_dim})")
else:
    print(f"Error: {img_path} not found.")

from PIL import Image
import os

img_path = r"figures/overall_drawio.png"
out_path = r"figures/overall_drawio_4_3.png"

if os.path.exists(img_path):
    with Image.open(img_path) as img:
        w, h = img.size
        # Target 4:3 aspect ratio (w / h = 4/3 => new_w = h * 4/3)
        new_w = int(h * 4 / 3)
        # Ensure it is even
        if new_w % 2 != 0:
            new_w += 1
            
        # Create a new white image with the target dimensions
        new_img = Image.new("RGBA", (new_w, h), (255, 255, 255, 255))
        
        # Paste the original image in the center
        x_offset = (new_w - w) // 2
        new_img.paste(img, (x_offset, 0))
        
        # Save as PNG
        new_img.convert("RGB").save(out_path, "PNG")
        print(f"Successfully created 4:3 image: {out_path} ({new_w}x{h})")
else:
    print(f"Error: {img_path} not found.")

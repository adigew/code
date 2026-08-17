import os
from PIL import Image, ImageChops

img_path = "figures/overall_drawio.png"

if os.path.exists(img_path):
    with Image.open(img_path) as img:
        # Convert to RGB if needed
        rgb_img = img.convert("RGB")
        # Invert image to find non-white bounding box (assuming white background)
        bg = Image.new("RGB", rgb_img.size, (255, 255, 255))
        diff = ImageChops.difference(rgb_img, bg)
        bbox = diff.getbbox()
        
        print(f"Original size: {img.size}")
        if bbox:
            print(f"Drawing bounding box (non-white content): {bbox}")
            w_content = bbox[2] - bbox[0]
            h_content = bbox[3] - bbox[1]
            print(f"Actual content size: {w_content}x{h_content} (ratio: {w_content/h_content:.2f})")
            
            # Show how much padding is currently inside the image
            top_pad = bbox[1]
            bottom_pad = img.size[1] - bbox[3]
            left_pad = bbox[0]
            right_pad = img.size[0] - bbox[2]
            print(f"Current internal padding: Top={top_pad}, Bottom={bottom_pad}, Left={left_pad}, Right={right_pad}")
        else:
            print("Image is entirely white.")
else:
    print(f"Error: {img_path} not found.")

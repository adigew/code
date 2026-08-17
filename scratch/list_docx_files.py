import os

files = os.listdir(".")
print("All DOCX files in current directory:")
for f in files:
    if f.lower().endswith(".docx"):
        print(f"  {f} (size: {os.path.getsize(f)} bytes)")

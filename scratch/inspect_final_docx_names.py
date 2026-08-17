import os

print("Files in bytes:")
for f in os.listdir("."):
    if "Tez" in f or "tez" in f:
        print(f"  Name: {f} | Bytes UTF-8: {f.encode('utf-8')} | Bytes CP1254: {f.encode('cp1254', errors='replace')}")

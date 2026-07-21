path = r"c:\Users\nesil.bor\Desktop\Folders\master\thesis\code\thesis_chapters\metu.cls"
with open(path, "rb") as f:
    content = f.read()

# Replace literal backslash-x-f-c with the actual UTF-8 byte sequence for 'ü'
old_bytes = b"Siber G\\xfcvenlik"
new_bytes = b"Siber G\xc3\xbcvenlik"

if old_bytes in content:
    content = content.replace(old_bytes, new_bytes)
    with open(path, "wb") as f:
        f.write(content)
    print("Successfully replaced!")
else:
    print("Could not find the target bytes!")

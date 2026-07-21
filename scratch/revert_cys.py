path = r"c:\Users\nesil.bor\Desktop\Folders\master\thesis\code\thesis_chapters\metu.cls"
with open(path, "rb") as f:
    content = f.read()

# Remove the custom department and option we added
content = content.replace(b"\\def\\@deptcys{Cyber Security} \\def\\@tdeptcys{Siber G\xc3\xbcvenlik}\r\n", b"")
content = content.replace(b"\\DeclareOption{cys}{\\DeclareDepartment{cys}}\r\n", b"")

with open(path, "wb") as f:
    f.write(content)
print("Reverted cys from metu.cls")

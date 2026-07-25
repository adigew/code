import os

workspace_dir = r"c:\Users\nesil.bor\Desktop\Folders\master\thesis\code"
for root, dirs, files in os.walk(workspace_dir):
    # Skip virtual env and dot directories
    dirs[:] = [d for d in dirs if d not in ["thesis", "venv", ".git", ".idea", "__pycache__"]]
    for file in files:
        if file.endswith((".py", ".ipynb")):
            filepath = os.path.join(root, file)
            if any(term in file.lower() for term in ["split", "train", "eval", "process", "dataset", "test"]):
                print(filepath)

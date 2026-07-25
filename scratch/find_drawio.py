import os

def find_drawio_files():
    for root, dirs, files in os.walk('.'):
        for file in files:
            if file.endswith('.drawio') or 'overall' in file.lower():
                print(os.path.join(root, file))

if __name__ == '__main__':
    find_drawio_files()

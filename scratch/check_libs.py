import sys

def check_libs():
    libs = ['pypdf', 'pdfplumber', 'fitz', 'reportlab', 'openpyxl']
    for lib in libs:
        try:
            __import__(lib)
            print(f"Library {lib} is installed.")
        except ImportError:
            print(f"Library {lib} is NOT installed.")

if __name__ == '__main__':
    check_libs()

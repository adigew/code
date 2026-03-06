
import pandas as pd
import os
os.environ['HF_HUB_DISABLE_SSL_VERIFY'] = '1'

files = [
    "spam_train.csv",
    "spam_eval.csv"
]

for f in files:
    print(f"\n{'='*20}\nInspecting {f}\n{'='*20}")
    if os.path.exists(f):
        try:
            # Try reading with increasing complexity of encodings for Turkish
            try:
                df = pd.read_csv(f, nrows=5)
            except UnicodeDecodeError:
                try:
                    df = pd.read_csv(f, nrows=5, encoding='utf-8')
                except UnicodeDecodeError:
                    try:
                        df = pd.read_csv(f, nrows=5, encoding='cp1254') # Common for Turkish Windows
                    except UnicodeDecodeError:
                        df = pd.read_csv(f, nrows=5, encoding='iso-8859-9') # Turkish ISO
            
            print(f"Columns: {list(df.columns)}")
            print(f"Shape (preview): {df.shape}")
            print("\nHead:")
            print(df.head())
        except Exception as e:
            print(f"Error reading {f}: {e}")
    else:
        print(f"File {f} does not exist.")

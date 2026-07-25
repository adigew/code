import os
import pandas as pd

output_dir = r"c:\Users\nesil.bor\Desktop\Folders\master\thesis\code\datasets\final"
files = {
    "train": "train.csv",
    "val": "val.csv",
    "test_mixed": "test_mixed.csv",
    "test_turkish": "test_turkish.csv"
}

for name, filename in files.items():
    filepath = os.path.join(output_dir, filename)
    if os.path.exists(filepath):
        df = pd.read_csv(filepath)
        total = len(df)
        phish = df['label'].sum()
        legit = total - phish
        tr_samples = len(df[df['language'] == 'tr']) if 'language' in df.columns else "N/A"
        print(f"{name.upper()} split:")
        print(f"  Total: {total}")
        print(f"  Phishing: {phish}")
        print(f"  Legitimate: {legit}")
        print(f"  Turkish: {tr_samples}")
    else:
        print(f"{name.upper()} file does not exist at {filepath}")

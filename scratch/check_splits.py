import pandas as pd
import os

def check_splits():
    output_dir = "datasets/final"
    train_file = os.path.join(output_dir, "train.csv")
    val_file = os.path.join(output_dir, "val.csv")
    test_mixed_file = os.path.join(output_dir, "test_mixed.csv")
    test_turkish_file = os.path.join(output_dir, "test_turkish.csv")
    
    for name, path in [("Train", train_file), ("Validation", val_file), ("Test Mixed", test_mixed_file), ("Test Turkish", test_turkish_file)]:
        if not os.path.exists(path):
            print(f"{name} file does not exist at {path}")
            continue
        df = pd.read_csv(path)
        print(f"\n=== {name} Statistics ===")
        print(f"Total Rows: {len(df)}")
        print("Label Distribution:")
        print(df['label'].value_counts())
        if 'language' in df.columns:
            print(f"Turkish count (raw 'tr'): {len(df[df['language'] == 'tr'])}")
            
if __name__ == '__main__':
    check_splits()

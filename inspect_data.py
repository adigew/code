
import pandas as pd
import io

def inspect_csv(file_path):
    print(f"\n--- Inspecting {file_path} ---")
    try:
        # Read only the first few rows to avoid loading the huge file
        df = pd.read_csv(file_path, nrows=5)
        print("Columns:")
        print(df.columns.tolist())
        print("\nHead (first 2 rows):")
        print(df.head(2))
        print("\nInfo:")
        print(df.info())
    except Exception as e:
        print(f"Error reading {file_path}: {e}")

if __name__ == "__main__":
    inspect_csv("meajor_preprocessed.csv")
    inspect_csv("meajor_cleaned.csv")

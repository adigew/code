
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os
os.environ['HF_HUB_DISABLE_SSL_VERIFY'] = '1'

def analyze_file(file_path):
    print(f"\n{'='*20}\nAnalyzing: {file_path}\n{'='*20}")
    if not os.path.exists(file_path):
        print("File not found.")
        return

    try:
        # Load data (low_memory=False to avoid warnings on mixed types)
        df = pd.read_csv(file_path, low_memory=False)
        print(f"Total Rows: {len(df)}")
        print(f"Columns: {list(df.columns)}")
        
        # Check Label Distribution
        if 'label' in df.columns:
            print("\n--- Class Distribution (label) ---")
            print(df['label'].value_counts(dropna=False))
            print(df['label'].value_counts(normalize=True, dropna=False))
        
        # Check Missing Values
        print("\n--- Missing Values ---")
        print(df.isnull().sum())
        
        # Columns of interest for text analysis
        text_cols = [c for c in ['body', 'subject', 'full_text'] if c in df.columns]
        
        for col in text_cols:
            print(f"\n--- Analysis of column: '{col}' ---")
            # Fillna to calculate length
            df[col] = df[col].fillna("")
            df[f'{col}_len'] = df[col].astype(str).apply(len)
            
            print(f"Average Length (chars): {df[f'{col}_len'].mean():.2f}")
            print(f"Min Length: {df[f'{col}_len'].min()}")
            print(f"Max Length: {df[f'{col}_len'].max()}")
            print(f"Empty/Blank count: {(df[col].str.strip() == '').sum()}")
            
        # Specific check for meajor_preprocessed features
        if 'language' in df.columns:
            print("\n--- Language Distribution ---")
            print(df['language'].value_counts().head(5))
            
    except Exception as e:
        print(f"Error analyzing {file_path}: {e}")

if __name__ == "__main__":
    analyze_file("meajor_preprocessed.csv")
    analyze_file("meajor_cleaned.csv")

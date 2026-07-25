import pandas as pd
import os

def analyze_languages():
    if os.path.exists('datasets/final/meajor_clean.csv'):
        csv_path = 'datasets/final/meajor_clean.csv'
    else:
        csv_path = 'meajor_clean.csv'
        
    df = pd.read_csv(csv_path, usecols=['language'])
    
    print("--- Top 10 languages raw ---")
    print(df['language'].value_counts().head(10))
    
    print("\n--- Top 10 languages normalized (split by ;) ---")
    df['lang_norm'] = df['language'].fillna('').str.split(';').str[0].str.strip()
    # If empty, map to unknown
    df.loc[df['lang_norm'] == '', 'lang_norm'] = 'unknown'
    print(df['lang_norm'].value_counts().head(10))

if __name__ == '__main__':
    analyze_languages()

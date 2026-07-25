import pandas as pd
import os

def check_stats():
    csv_path = 'datasets/final/meajor_clean.csv'
    if not os.path.exists(csv_path):
        print(f"Error: {csv_path} does not exist")
        return
        
    df = pd.read_csv(csv_path, usecols=['label', 'language'])
    print(f"Total Rows: {len(df)}")
    
    print("\n--- Class Counts ---")
    print(df['label'].value_counts())
    
    print("\n--- Language Counts (Raw) ---")
    print(df['language'].value_counts().head(10))
    
    print("\n--- Language Counts (Normalized by splitting on ';') ---")
    df['lang_norm'] = df['language'].fillna('').str.split(';').str[0].str.strip()
    df.loc[df['lang_norm'] == '', 'lang_norm'] = 'unknown'
    print(df['lang_norm'].value_counts().head(10))
    
    print("\n--- Turkish Samples by Label (Raw 'tr') ---")
    print(df[df['language'] == 'tr']['label'].value_counts())
    
    print("\n--- Turkish Samples by Label (Normalized 'tr') ---")
    print(df[df['lang_norm'] == 'tr']['label'].value_counts())

if __name__ == '__main__':
    check_stats()

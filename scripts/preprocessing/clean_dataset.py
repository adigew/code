
import pandas as pd
import os
os.environ['HF_HUB_DISABLE_SSL_VERIFY'] = '1'

INPUT_FILE = 'meajor_merged_v2.csv'
OUTPUT_FILE = 'meajor_clean.csv'

# Conserve ONLY these columns
KEEP_COLUMNS = ['sender', 'subject', 'body', 'label', 'language', 'source']

def main():
    print(f"Loading {INPUT_FILE}...")
    try:
        df = pd.read_csv(INPUT_FILE, low_memory=False) # low_memory=False to avoid warning on mixed types
    except Exception as e:
        print(f"Error: {e}")
        return

    print(f"Original shape: {df.shape}")

    # 1. Select Columns
    # Ensure they exist
    existing_cols = [c for c in KEEP_COLUMNS if c in df.columns]
    df_clean = df[existing_cols].copy()
    
    # 2. Drop rows where essential Content is missing
    # We NEED 'body' and 'label' for training.
    # 'subject' or 'sender' can be empty (treated as empty string), but body is critical.
    before_drop = len(df_clean)
    df_clean = df_clean.dropna(subset=['body', 'label'])
    after_drop = len(df_clean)
    print(f"Dropped {before_drop - after_drop} rows with missing Body or Label.")

    # 2.5 Truncate extremely long emails (e.g., >30k chars) for tokenization efficiency
    # 30,000 chars is roughly 7,000-8,000 tokens, safely within most LLM context windows
    MAX_BODY_LEN = 30000
    print(f"Truncating email bodies to {MAX_BODY_LEN} characters...")
    df_clean['body'] = df_clean['body'].astype(str).str.slice(0, MAX_BODY_LEN)

    # 3. Clean Label
    # Ensure label is int (0 or 1)
    df_clean['label'] = df_clean['label'].astype(int)

    # 4. Fill NaNs in other text columns with empty string
    # UPDATE: For Subject, use explicit placeholder as requested
    df_clean['subject'] = df_clean['subject'].fillna("[NO SUBJECT]")
    df_clean['subject'] = df_clean['subject'].replace('', "[NO SUBJECT]")
    
    fill_cols = ['sender', 'language', 'source']
    for c in fill_cols:
        if c in df_clean.columns:
            df_clean[c] = df_clean[c].fillna("Unknown")

    # 4.5 Clean newlines/tabs in text to prevent CSV breakage
    # Replacing \n and \r with space makes it safer for simple CSV parsers, 
    # though strict CSV quoting should handle it. Let's do both for safety.
    for col in ['subject', 'body', 'sender']:
        if col in df_clean.columns:
            df_clean[col] = df_clean[col].astype(str).str.replace(r'[\r\n]+', ' ', regex=True)

    print(f"Final shape: {df_clean.shape}")
    print("Label distribution:")
    print(df_clean['label'].value_counts())

    # 5. Save with strict quoting
    import csv
    df_clean.to_csv(OUTPUT_FILE, index=False, quoting=csv.QUOTE_ALL, escapechar='\\')
    print(f"Saved to {OUTPUT_FILE}")

if __name__ == "__main__":
    main()

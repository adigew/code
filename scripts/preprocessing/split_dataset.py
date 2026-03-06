import pandas as pd
from sklearn.model_selection import train_test_split
import os
os.environ['HF_HUB_DISABLE_SSL_VERIFY'] = '1'

def format_text(row):
    sender = str(row['sender']) if pd.notna(row['sender']) else ""
    subject = str(row['subject']) if pd.notna(row['subject']) else ""
    body = str(row['body']) if pd.notna(row['body']) else ""
    
    return f"Sender: {sender}\nSubject: {subject}\n\nBody:\n{body}"

def main():
    input_file = "datasets/final/meajor_clean.csv"
    output_dir = "datasets/final"
    
    print(f"Loading dataset from {input_file}...")
    df = pd.read_csv(input_file)
    print(f"Initial shape: {df.shape}")
    
    # Fill NAs to handle missing textual data safely
    df['sender'] = df['sender'].fillna("")
    df['subject'] = df['subject'].fillna("")
    df['body'] = df['body'].fillna("")
    
    print("Merging columns into 'text'...")
    df['text'] = df.apply(format_text, axis=1)
    
    # We will keep text, label, language, source for complete traceability
    df_clean = df[['text', 'label', 'language', 'source']].copy()
    
    print("Performing stratified split (80/10/10)...")
    # First, split into train and temp (val + test) - 80% / 20%
    train_df, temp_df = train_test_split(df_clean, test_size=0.20, stratify=df_clean['label'], random_state=42)
    
    # Second, split temp into val and test_mixed - 50% / 50% (of the 20%, so 10% each of total)
    val_df, test_mixed_df = train_test_split(temp_df, test_size=0.50, stratify=temp_df['label'], random_state=42)
    
    print("Extracting Turkish-only test set...")
    test_turkish_df = test_mixed_df[test_mixed_df['language'] == 'tr'].copy()
    
    # Save the splits
    train_file = os.path.join(output_dir, "train.csv")
    val_file = os.path.join(output_dir, "val.csv")
    test_mixed_file = os.path.join(output_dir, "test_mixed.csv")
    test_turkish_file = os.path.join(output_dir, "test_turkish.csv")
    
    print(f"Saving datasets to {output_dir}...")
    train_df.to_csv(train_file, index=False)
    val_df.to_csv(val_file, index=False)
    test_mixed_df.to_csv(test_mixed_file, index=False)
    test_turkish_df.to_csv(test_turkish_file, index=False)
    
    print("\n--- Split Statistics ---")
    print(f"Train set: {len(train_df)} samples")
    print(f"  Phishing: {train_df['label'].sum()} ({train_df['label'].mean():.1%})")
    print(f"  Turkish: {len(train_df[train_df['language'] == 'tr'])} samples")
    
    print(f"\nValidation set: {len(val_df)} samples")
    print(f"  Phishing: {val_df['label'].sum()} ({val_df['label'].mean():.1%})")
    print(f"  Turkish: {len(val_df[val_df['language'] == 'tr'])} samples")
    
    print(f"\nTest Mixed set: {len(test_mixed_df)} samples")
    print(f"  Phishing: {test_mixed_df['label'].sum()} ({test_mixed_df['label'].mean():.1%})")
    print(f"  Turkish: {len(test_mixed_df[test_mixed_df['language'] == 'tr'])} samples")
    
    print(f"\nTest Turkish set (Turkish ONLY): {len(test_turkish_df)} samples")
    print(f"  Phishing: {test_turkish_df['label'].sum()} ({test_turkish_df['label'].mean():.1%})")
    
    print("\nDone! Dataset successfully prepared for fine-tuning.")

if __name__ == "__main__":
    main()

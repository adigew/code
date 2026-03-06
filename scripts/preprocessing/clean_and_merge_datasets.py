
import pandas as pd
import numpy as np
import os
os.environ['HF_HUB_DISABLE_SSL_VERIFY'] = '1'

def clean_turkish_phishing(file_path):
    print(f"Processing {file_path}...")
    try:
        # Try UTF-8 first (it seemed correct in inspection)
        df = pd.read_csv(file_path, encoding='utf-8')
    except (UnicodeDecodeError, FileNotFoundError):
        try:
             df = pd.read_csv(file_path, encoding='cp1254')
        except:
             try:
                df = pd.read_csv(file_path, encoding='iso-8859-9')
             except Exception as e:
                print(f"Failed to load {file_path}: {e}")
                return None

    print(f"Loaded columns: {list(df.columns)}")
    
    # Normalize column names for robust matching
    df.columns = [c.strip() for c in df.columns]
    
    # smart rename looking for keywords if exact match fails
    rename_map = {}
    for c in df.columns:
        if 'Konu' in c: rename_map[c] = 'subject'
        elif 'çerik' in c or 'cerik' in c: rename_map[c] = 'body' # handle İçerik encoding issues
        elif 'Kategori' in c: rename_map[c] = 'label'
    
    print(f"Renaming map: {rename_map}")
    df = df.rename(columns=rename_map)
    
    # Map labels: 'Oltalama' -> 1, 'Güvenilir' -> 0
    label_map = {'Oltalama': 1, 'Güvenilir': 0}
    df['label'] = df['label'].map(label_map)
    
    # Filter valid labels if any unmapped
    df = df.dropna(subset=['label'])
    
    # Add language
    df['language'] = 'tr'
    
    # Select relevant columns
    return df[['subject', 'body', 'label', 'language']]

def clean_trspam(file_path):
    print(f"Processing {file_path}...")
    try:
        df = pd.read_csv(file_path) # Default utf-8
    except Exception as e:
        print(f"Pandas load failed ({e}), trying custom parsing for {file_path}...")
        try:
            data = []
            with open(file_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
            
            # Assume header is first line
            # We know cols are Text, Classification from inspection
            for line in lines[1:]:
                line = line.strip()
                if not line: continue
                # Split on last comma
                parts = line.rsplit(',', 1)
                if len(parts) == 2:
                    data.append(parts)
            
            df = pd.DataFrame(data, columns=['Text', 'Classification'])
            print(f"Custom parsing loaded {len(df)} rows.")
        except Exception as e2:
            print(f"Custom parsing also failed: {e2}")
            return None
        
    # 'Text' -> 'body', 'Classification' -> 'label'
    if 'Text' in df.columns and 'Classification' in df.columns:
        df = df.rename(columns={'Text': 'body', 'Classification': 'label'})
    else:
        # Fallback if columns meant something else
        print(f"Unexpected columns in trspam: {df.columns}")
        # Try index based if 2 columns
        if len(df.columns) == 2:
             df.columns = ['body', 'label']
    
    # Subject is missing, set to empty
    df['subject'] = ""
    
    # Map labels: 'spam' -> 1, 'ham' -> 0 (case insensitive)
    # Ensure label is string to operate on it
    df['label'] = df['label'].astype(str)
    df['label'] = df['label'].apply(lambda x: 1 if 'spam' in x.lower() else 0)
    
    df['language'] = 'tr'
    
    return df[['subject', 'body', 'label', 'language']]

def clean_spam_train_eval(file_path):
    print(f"Processing {file_path}...")
    try:
        df = pd.read_csv(file_path)
    except:
        try:
            df = pd.read_csv(file_path, encoding='cp1254')
        except Exception as e:
            print(f"Failed to load {file_path}: {e}")
            return None

    # 'text' -> 'body', 'labels' -> 'label'
    df = df.rename(columns={'text': 'body', 'labels': 'label'})
    
    df['subject'] = ""
    
    # Ensure labels are int
    df['label'] = pd.to_numeric(df['label'], errors='coerce').fillna(0).astype(int)
    
    # Assume Turkish for these as they came with the request, but can be mixed
    # We'll default to 'tr' for consistency with the request "Turkish dataset"
    df['language'] = 'tr' 
    
    return df[['subject', 'body', 'label', 'language']]

def load_meajor(file_path):
    print(f"Processing {file_path}...")
    if not os.path.exists(file_path):
        print(f"{file_path} not found.")
        return None
    
    df = pd.read_csv(file_path, low_memory=False)
    
    # Ensure columns exist
    if 'subject' not in df.columns:
        df['subject'] = ""
    if 'body' not in df.columns:
         # Fallback if body is missing but maybe 'text' exists
        if 'text' in df.columns:
            df['body'] = df['text']
        else:
            df['body'] = ""
            
    # meajor has 'language', 'label'
    
    # Select only common columns for merging stability
    cols = ['subject', 'body', 'label', 'language']
    # Add any extra numeric features if we want to keep them, 
    # but for LLM finetuning, text is key. 
    # For XGBoost, we might calculate features later from text if missing.
    
    # If we want to keep original features of meajor, we should perhaps *not* restrict columns 
    # and fill NaNs for new datasets. 
    # BUT: The user request is "arrange this dataset then merged". 
    # Simplicity: Merge text/label/lang. Features can be re-extracted.
    # However, meajor is large (500MB). Re-extracting features might be expensive.
    # Let's keep all columns from meajor, and align new datasets to it.
    
    return df

def main():
    datasets = []
    
    # 1. Turkish Phishing
    df_tp = clean_turkish_phishing("turkish_phishing_dataset.csv")
    if df_tp is not None: datasets.append(df_tp)
    
    # 2. TR Spam
    df_tr = clean_trspam("trspam.csv")
    if df_tr is not None: datasets.append(df_tr)
    
    # 3. Spam Train/Eval
    df_train = clean_spam_train_eval("spam_train.csv")
    if df_train is not None: datasets.append(df_train)
    
    df_eval = clean_spam_train_eval("spam_eval.csv")
    if df_eval is not None: datasets.append(df_eval)
    
    # 4. Old Dataset
    df_meajor = load_meajor("meajor_preprocessed.csv")
    
    if df_meajor is None and not datasets:
        print("No data loaded.")
        return

    print("Merging datasets...")
    
    # Concatenate new datasets first
    if datasets:
        new_data = pd.concat(datasets, ignore_index=True)
        print(f"New data shape: {new_data.shape}")
    else:
        new_data = pd.DataFrame()
        
    # Merge with Meajor
    if df_meajor is not None:
        # Align columns: new data might need to be concatenated to meajor
        # We prefer to keep all meajor columns. New rows will have NaNs for existing features.
        final_df = pd.concat([df_meajor, new_data], ignore_index=True)
    else:
        final_df = new_data
        
    print(f"Combined shape before dedup: {final_df.shape}")
    
    # Deduplicate based on body if body is not empty
    # Filter out empty bodies first just to be safe?
    # Actually, subject+body is the key.
    
    final_df['body'] = final_df['body'].fillna('')
    final_df['subject'] = final_df['subject'].fillna('')
    
    # Create a hash or just dup on text columns
    # Dropping duplicates where BOTH subject and body are same
    final_df = final_df.drop_duplicates(subset=['subject', 'body'])
    
    print(f"Final shape after dedup: {final_df.shape}")
    print(f"Label distribution:\n{final_df['label'].value_counts()}")
    print(f"Language distribution:\n{final_df['language'].value_counts()}")
    
    output_file = "meajor_merged.csv"
    final_df.to_csv(output_file, index=False)
    print(f"Saved merged dataset to {output_file}")

if __name__ == "__main__":
    main()

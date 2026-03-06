
import pandas as pd
import os
os.environ['HF_HUB_DISABLE_SSL_VERIFY'] = '1'
import re

# Configuration
VESTA_DIR = 'vesta'
OUTPUT_FILE = 'vesta_merged_ready.csv'
TARGET_COLUMNS = ['sender', 'sender_domain', 'receiver', 'receiver_domain', 'date', 'subject', 'body', 'urls', 'label', 'language', 'source']

def extract_subject_body(text):
    """
    Extracts Subject and Body from the raw email text.
    Assumes format like "**Konu:** <subject>\n\n<body>" or similar.
    """
    if not isinstance(text, str):
        return "", ""
    
    # regex for Subject (Konu)
    # Matches "**Konu:**", "**Konu**:", "Konu:", "Subject:"
    # Also handle simpler cases where it might just be the first line if it looks like a header? 
    # For now, stick to explicit headers.
    subject_match = re.search(r'(?:\*\*|)(?:Konu|Subject|Başlık)(?:\*\*|):\s*(.*?)(?:\n|$)', text, re.IGNORECASE)
    
    subject = ""
    body = text
    
    if subject_match:
        subject = subject_match.group(1).strip()
        # Body is everything after the subject line
        # We find where the match ended
        body = text[subject_match.end():].strip()
    else:
        # Fallback: specific to the datasets observed where no subject is present
        # We can try to assume the first line is subject IF it's short?
        # But safest is to leave Subject empty or "No Subject"
        subject = "No Subject"
        
    return subject, body

def process_file(filepath, default_label):
    print(f"Processing {filepath}...")
    try:
        df = pd.read_csv(filepath)
    except Exception as e:
        print(f"Error reading {filepath}: {e}")
        return pd.DataFrame()

    processed_rows = []
    
    for _, row in df.iterrows():
        raw_email = row.get('email', '')
        subject, body = extract_subject_body(raw_email)
        
        # Map Language
        lang_raw = row.get('detected_language', 'tr')
        lang = 'tr' 
        if isinstance(lang_raw, str):
            if 'english' in lang_raw.lower(): lang = 'en'
            elif 'turkish' in lang_raw.lower(): lang = 'tr'
            else: lang = lang_raw[:2].lower()

        new_row = {
            'sender': 'Unknown', # Metadata not available
            'sender_domain': 'Unknown',
            'receiver': 'Unknown',
            'receiver_domain': 'Unknown',
            'date': '2025-01-01', # Synthetic date
            'subject': subject,
            'body': body,
            'urls': row.get('URL', ''),
            'label': default_label,
            'language': lang,
            'source': 'vesta_synthetic'
        }
        processed_rows.append(new_row)
        
    return pd.DataFrame(processed_rows)

def main():
    if not os.path.exists(VESTA_DIR):
        print(f"Directory {VESTA_DIR} not found.")
        return

    all_dfs = []
    
    # List all CSVs
    files = [f for f in os.listdir(VESTA_DIR) if f.endswith('.csv')]
    
    for f in files:
        path = os.path.join(VESTA_DIR, f)
        
        # Determine label from filename
        if 'phishing' in f.lower():
            label = 1
        elif 'legit' in f.lower():
            label = 0
        else:
            print(f"Skipping {f} (cannot determine label from filename)")
            continue
            
        df = process_file(path, label)
        if not df.empty:
            all_dfs.append(df)
            
    if all_dfs:
        merged_df = pd.concat(all_dfs, ignore_index=True)
        # Ensure target columns exist
        for col in TARGET_COLUMNS:
            if col not in merged_df.columns:
                merged_df[col] = None
                
        # Select and reorder columns
        final_df = merged_df[TARGET_COLUMNS]
        
        final_df.to_csv(OUTPUT_FILE, index=False)
        print(f"\nSuccessfully merged {len(final_df)} rows into {OUTPUT_FILE}")
        print(final_df['label'].value_counts())
    else:
        print("No data found.")

if __name__ == "__main__":
    main()

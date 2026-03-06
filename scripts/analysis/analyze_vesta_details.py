
import pandas as pd
import os
os.environ['HF_HUB_DISABLE_SSL_VERIFY'] = '1'
import glob

VESTA_DIR = 'vesta'

def analyze_vesta():
    print("Analyzing Vesta Dataset Details...")
    
    files = glob.glob(os.path.join(VESTA_DIR, '*.csv'))
    
    total_rows = 0
    stats = {
        'cialdini': {},
        'tone': {},
        'sector': {},
        'label': {0: 0, 1: 0}
    }
    
    for f in files:
        try:
            df = pd.read_csv(f, low_memory=False)
            print(f"\nFile: {os.path.basename(f)} (Rows: {len(df)})")
            total_rows += len(df)
            
            # Label
            if 'label' in df.columns:
                counts = df['label'].value_counts().to_dict()
                for k, v in counts.items():
                    stats['label'][k] = stats['label'].get(k, 0) + v
            
            # Cialdini (Phishing mainly)
            if 'cialdini' in df.columns:
                counts = df['cialdini'].value_counts().to_dict()
                for k, v in counts.items():
                    stats['cialdini'][k] = stats['cialdini'].get(k, 0) + v
            
            # Tone
            if 'tone' in df.columns:
                counts = df['tone'].value_counts().to_dict()
                for k, v in counts.items():
                    stats['tone'][k] = stats['tone'].get(k, 0) + v
            
            # Sector/Category
            # Some files might have 'sector', some 'category'. Let's aggregate both if present.
            for col in ['sector', 'category']:
                if col in df.columns:
                    counts = df[col].value_counts().to_dict()
                    for k, v in counts.items():
                        stats['sector'][k] = stats['sector'].get(k, 0) + v
                        
        except Exception as e:
            print(f"Error reading {f}: {e}")

    print("\n" + "="*30)
    print(f"TOTAL VESTA ROWS: {total_rows}")
    print("="*30)
    
    print("\n--- Label Distribution ---")
    print(stats['label'])
    
    print("\n--- Cialdini Principles (Phishing Tactics) ---")
    # Sort by count
    sorted_cialdini = sorted(stats['cialdini'].items(), key=lambda x: x[1], reverse=True)
    for k, v in sorted_cialdini:
        print(f"{k}: {v}")

    print("\n--- Tone Distribution ---")
    sorted_tone = sorted(stats['tone'].items(), key=lambda x: x[1], reverse=True)
    for k, v in sorted_tone:
        print(f"{k}: {v}")
        
    print("\n--- Sector/Category (Top 15) ---")
    sorted_sector = sorted(stats['sector'].items(), key=lambda x: x[1], reverse=True)
    for k, v in sorted_sector[:15]:
        print(f"{k}: {v}")

if __name__ == "__main__":
    analyze_vesta()

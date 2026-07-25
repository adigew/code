import pandas as pd
import glob
import os

def analyze_details():
    vesta_dir = 'vesta'
    legit_files = [
        'DropLE-GE-deepseek-merged-legit.csv',
        'DropLE-GE-gpt-oss-merged-legit.csv'
    ]
    
    # 1. Analyze Vesta Legit Sectors
    print("--- VESTA LEGIT SECTOR COUNTS ---")
    legit_sector_counts = {}
    for f_name in legit_files:
        path = os.path.join(vesta_dir, f_name)
        df = pd.read_csv(path, low_memory=False)
        for col in ['sector', 'category']:
            if col in df.columns:
                counts = df[col].value_counts().to_dict()
                for k, v in counts.items():
                    legit_sector_counts[k] = legit_sector_counts.get(k, 0) + v
    
    sorted_legit_sectors = sorted(legit_sector_counts.items(), key=lambda x: x[1], reverse=True)
    for k, v in sorted_legit_sectors:
        print(f"{k}: {v}")
    print(f"Total legit sectors sum: {sum(legit_sector_counts.values())}")
    
    # 2. Analyze Meajor Clean Languages
    print("\n--- MEAJOR CLEAN LANGUAGE COUNTS ---")
    try:
        # Check if the file is in datasets/final/meajor_clean.csv or root
        if os.path.exists('datasets/final/meajor_clean.csv'):
            csv_path = 'datasets/final/meajor_clean.csv'
        elif os.path.exists('meajor_clean.csv'):
            csv_path = 'meajor_clean.csv'
        else:
            print("meajor_clean.csv not found")
            return
            
        df_meajor = pd.read_csv(csv_path, usecols=['language'])
        lang_counts = df_meajor['language'].value_counts()
        print(lang_counts)
    except Exception as e:
        print(f"Error reading meajor_clean: {e}")

if __name__ == '__main__':
    analyze_details()

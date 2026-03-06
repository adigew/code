
import pandas as pd
import os
os.environ['HF_HUB_DISABLE_SSL_VERIFY'] = '1'

MAIN_DATASET = 'meajor_merged.csv'
VESTA_DATASET = 'vesta_merged_ready.csv'
OUTPUT_DATASET = 'meajor_merged_v2.csv'

def main():
    print(f"Loading main dataset: {MAIN_DATASET}...")
    try:
        df_main = pd.read_csv(MAIN_DATASET, low_memory=False)
        print(f"Main dataset rows: {len(df_main)}")
    except Exception as e:
        print(f"Error loading main dataset: {e}")
        return

    print(f"Loading vesta dataset: {VESTA_DATASET}...")
    try:
        df_vesta = pd.read_csv(VESTA_DATASET)
        print(f"Vesta dataset rows: {len(df_vesta)}")
    except Exception as e:
        print(f"Error loading vesta dataset: {e}")
        return

    print("Merging...")
    # Concat will align columns and fill missing ones with NaN
    df_merged = pd.concat([df_main, df_vesta], ignore_index=True)
    
    print(f"Total rows after merge: {len(df_merged)}")
    
    print(f"Saving to {OUTPUT_DATASET}...")
    df_merged.to_csv(OUTPUT_DATASET, index=False)
    print("Done.")

if __name__ == "__main__":
    main()

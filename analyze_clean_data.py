
import pandas as pd

DATASET_FILE = 'meajor_clean.csv'

def analyze_column(df, col_name):
    print(f"\n--- Analysis: {col_name} ---")
    if col_name not in df.columns:
        print(f"Column '{col_name}' not found.")
        return

    # Basic stats
    unique_count = df[col_name].nunique()
    print(f"Unique values: {unique_count}")
    
    # Value counts for categorical/low cardinality
    if unique_count < 50:
        print("Value Counts:")
        print(df[col_name].value_counts())
    else:
        print("Top 5 most frequent:")
        print(df[col_name].value_counts().head(5))

    # Length analysis for text
    if df[col_name].dtype == object and col_name in ['sender', 'subject', 'body']:
        # Fill NA temporarily for length calculation
        lengths = df[col_name].fillna('').astype(str).apply(len)
        print(f"Text Length (chars) - Mean: {lengths.mean():.1f}, Min: {lengths.min()}, Max: {lengths.max()}")
        print(f"Empty/Blank count: {(lengths == 0).sum()}")


def main():
    with open('analysis_report.txt', 'w', encoding='utf-8') as f:
        def log(msg):
            # print(msg) # Optional: comment out if console issues persist
            f.write(str(msg) + "\n")

        log(f"Loading {DATASET_FILE}...")
        try:
            df = pd.read_csv(DATASET_FILE, low_memory=False)
        except Exception as e:
            log(f"Error loading file: {e}")
            return

        log(f"Total Rows: {len(df)}")
        log(f"Columns: {list(df.columns)}")
        
        # 1. Label Analysis (Target)
        log("\n--- Analysis: label ---")
        log(df['label'].value_counts())

        # 2. Language Analysis
        log("\n--- Analysis: language ---")
        log(f"Unique: {df['language'].nunique()}")
        log(df['language'].value_counts().head(10))

        # 3. Source Analysis
        log("\n--- Analysis: source ---")
        log(df['source'].value_counts())
        
        # 4. Sender Analysis
        log("\n--- Analysis: sender ---")
        log(f"Unique: {df['sender'].nunique()}")
        log(df['sender'].value_counts().head(5))

        # 5. Text Stats
        for col in ['subject', 'body']:
            log(f"\n--- Analysis: {col} ---")
            lengths = df[col].fillna('').astype(str). apply(len)
            log(f"Mean Length: {lengths.mean():.1f}")
            log(f"Min: {lengths.min()}, Max: {lengths.max()}")
            log(f"Empty Count: {(lengths == 0).sum()}")

if __name__ == "__main__":
    main()



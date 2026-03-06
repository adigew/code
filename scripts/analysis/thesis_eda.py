
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os
os.environ['HF_HUB_DISABLE_SSL_VERIFY'] = '1'

# Configuration
DATA_FILE = 'meajor_clean.csv'
OUTPUT_REPORT = 'thesis_eda_report.txt'
PLOT_DIR = 'plots'

if not os.path.exists(PLOT_DIR):
    os.makedirs(PLOT_DIR)

def main():
    print(f"Loading {DATA_FILE}...")
    try:
        df = pd.read_csv(DATA_FILE, low_memory=False)
    except Exception as e:
        print(f"Error: {e}")
        return

    # Open report file
    with open(OUTPUT_REPORT, 'w', encoding='utf-8') as f:
        def log(msg):
            print(msg)
            f.write(str(msg) + "\n")

        log("=== THESIS DATASET EXPLORATORY DATA ANALYSIS (EDA) ===\n")
        log(f"Dataset: {DATA_FILE}")
        log(f"Total Rows: {len(df)}")
        log(f"Total Columns: {len(df.columns)}\n")

        # 1. Class Balance (Label)
        log("--- 1. Class Distribution (Target Variable) ---")
        val_counts = df['label'].value_counts()
        log(val_counts)
        log(f"Phishing Ratio: {val_counts[1] / len(df):.2%}")
        log(f"Legitimate Ratio: {val_counts[0] / len(df):.2%}\n")

        # Plot 1: Class Balance
        plt.figure(figsize=(6, 4))
        sns.countplot(x='label', data=df)
        plt.title('Target Variable Distribution (0=Legit, 1=Phishing)')
        plt.savefig(os.path.join(PLOT_DIR, 'class_distribution.png'))
        plt.close()
        log(f"Saved plot: {PLOT_DIR}/class_distribution.png\n")

        # 2. Language Analysis
        log("--- 2. Language Distribution ---")
        lang_counts = df['language'].value_counts().head(10)
        log(lang_counts)
        
        # Calculate specifically for TR and EN
        tr_count = df[df['language'].str.contains('tr', case=False, na=False)].shape[0]
        en_count = df[df['language'].str.contains('en', case=False, na=False)].shape[0]
        log(f"\nSpecific Language Check:")
        log(f"Turkish (Broad Match 'tr'): {tr_count} ({tr_count/len(df):.1%})")
        log(f"English (Broad Match 'en'): {en_count} ({en_count/len(df):.1%})\n")

        # Plot 2: Top 10 Languages
        plt.figure(figsize=(10, 6))
        lang_counts.plot(kind='bar')
        plt.title('Top 10 Languages in Dataset')
        plt.xlabel('Language Code')
        plt.ylabel('Count')
        plt.tight_layout()
        plt.savefig(os.path.join(PLOT_DIR, 'language_distribution.png'))
        plt.close()
        log(f"Saved plot: {PLOT_DIR}/language_distribution.png\n")

        # 3. Source Analysis (Where did data come from?)
        log("--- 3. Data Source Distribution ---")
        source_counts = df['source'].value_counts()
        log(source_counts)
        log("")

        # Plot 3: Source Distribution
        plt.figure(figsize=(10, 6))
        source_counts.plot(kind='barh')
        plt.title('Distribution of Data Sources')
        plt.xlabel('Count')
        plt.tight_layout()
        plt.savefig(os.path.join(PLOT_DIR, 'source_distribution.png'))
        plt.close()
        log(f"Saved plot: {PLOT_DIR}/source_distribution.png\n")

        # 4. Text Length Analysis (Feature Engineering potential)
        log("--- 4. Text Length Analysis (Characters) ---")
        # Calc lengths
        df['subject_len'] = df['subject'].fillna('').astype(str).apply(len)
        df['body_len'] = df['body'].fillna('').astype(str).apply(len)

        # Subject Stats
        log("Subject Length Statistics:")
        log(df.groupby('label')['subject_len'].describe())
        log("")
        
        # Body Stats
        log("Body Length Statistics:")
        log(df.groupby('label')['body_len'].describe())

        # Plot 4: Body Length Distribution (Log Scale for readability)
        plt.figure(figsize=(10, 6))
        sns.histplot(data=df, x='body_len', hue='label', element="step", stat="density", common_norm=False, log_scale=True)
        plt.title('Distribution of Email Body Lengths (Log Scale)')
        plt.xlabel('Length (Characters)')
        plt.savefig(os.path.join(PLOT_DIR, 'body_length_distribution.png'))
        plt.close()
        log(f"Saved plot: {PLOT_DIR}/body_length_distribution.png\n")

        # 5. Missing Values Check
        log("--- 5. Missing Values Summary ---")
        log(df.isnull().sum())
        
        log("\n=== END OF REPORT ===")

if __name__ == "__main__":
    main()

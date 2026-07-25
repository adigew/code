import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os
import numpy as np

# Style Configuration for Academic look
sns.set_theme(style="whitegrid", context="paper", font_scale=1.2)
plt.rcParams['font.family'] = 'sans-serif' # Or 'serif' for LaTeX look
plt.rcParams['figure.dpi'] = 300
plt.rcParams['savefig.bbox'] = 'tight'

OUTPUT_DIR = 'thesis_plots_v2'
if not os.path.exists(OUTPUT_DIR):
    os.makedirs(OUTPUT_DIR)

# Data - Hardcoded OLTA-TR stats from analysis to ensure consistency with text
OLTA_TR_PHISHING = {
    'Scarcity': 1593, 'Consistency': 1592, 'Reciprocity': 1590,
    'Liking': 1582, 'Social Proof': 1576, 'Authority': 1575, 'Unity': 1574
}
OLTA_TR_LEGIT = {
    'Education': 1444, 'Defense': 1374, 'Finance': 1329,
    'Public Sector': 1180, 'Technology': 1178, 'Retail': 718
}

def plot_vesta_breakdown():
    # 1. Phishing Principles (Horizontal Bar)
    plt.figure(figsize=(10, 6))
    principles = list(OLTA_TR_PHISHING.keys())
    counts = list(OLTA_TR_PHISHING.values())
    
    # Sort
    sorted_idx = np.argsort(counts)
    principles = [principles[i] for i in sorted_idx]
    counts = [counts[i] for i in sorted_idx]
    
    bars = plt.barh(principles, counts, color=sns.color_palette("Reds_d", n_colors=len(counts)))
    plt.xlabel('Number of Samples')
    plt.title('OLTA-TR Phishing Dataset: Distribution of Cialdini Principles', weight='bold')
    plt.grid(axis='x', linestyle='--', alpha=0.7)
    
    # Add counts
    for bar in bars:
        width = bar.get_width()
        plt.text(width - 120, bar.get_y() + bar.get_height()/2, f'{int(width)}', 
                 va='center', color='white', fontweight='bold', fontsize=10)
                 
    plt.savefig(f"{OUTPUT_DIR}/vesta_phishing_principles.png")
    if not os.path.exists("figures"):
        os.makedirs("figures")
    plt.savefig("figures/vesta_phishing_principles.png")
    
    # Also save with the new name
    plt.savefig(f"{OUTPUT_DIR}/olta_tr_phishing_principles.png")
    plt.savefig("figures/olta_tr_phishing_principles.png")
    plt.close()

    # 2. Legit Sectors (Horizontal Bar)
    plt.figure(figsize=(10, 6))
    sectors = list(OLTA_TR_LEGIT.keys())
    counts = list(OLTA_TR_LEGIT.values())
    
    sorted_idx = np.argsort(counts)
    sectors = [sectors[i] for i in sorted_idx]
    counts = [counts[i] for i in sorted_idx]

    bars = plt.barh(sectors, counts, color=sns.color_palette("Greens_d", n_colors=len(counts)))
    plt.xlabel('Number of Samples')
    plt.title('OLTA-TR Legitimate Dataset: Sectoral Distribution', weight='bold')
    plt.grid(axis='x', linestyle='--', alpha=0.7)
    
    for bar in bars:
        width = bar.get_width()
        plt.text(width + 10, bar.get_y() + bar.get_height()/2, f'{int(width)}', 
                 va='center', fontweight='bold', fontsize=10)

    plt.savefig(f"{OUTPUT_DIR}/vesta_legit_sectors.png")
    plt.savefig("figures/vesta_legit_sectors.png")
    
    # Also save with the new name
    plt.savefig(f"{OUTPUT_DIR}/olta_tr_legit_sectors.png")
    plt.savefig("figures/olta_tr_legit_sectors.png")
    plt.close()

def plot_global_stats():
    print("Loading meajor_clean.csv...")
    try:
        csv_path = 'meajor_clean.csv'
        if not os.path.exists(csv_path):
            csv_path = 'datasets/final/meajor_clean.csv'
        df = pd.read_csv(csv_path, usecols=['label', 'source', 'language', 'body'])
    except Exception as e:
        print(f"Error loading main dataset: {e}")
        return

    # 3. Class Balance (Donut Chart)
    plt.figure(figsize=(7, 7))
    counts = df['label'].value_counts()
    labels = ['Phishing (52.7%)', 'Legitimate (47.3%)']
    colors = ['#ff9999', '#66b3ff']
    
    plt.pie(counts, labels=labels, colors=colors, startangle=90, pctdistance=0.85, explode=(0.05, 0))
    # Draw circle
    centre_circle = plt.Circle((0,0),0.70,fc='white')
    fig = plt.gcf()
    fig.gca().add_artist(centre_circle)
    
    plt.title('Global Class Balance', weight='bold')
    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}/global_class_balance.png")
    plt.savefig("figures/global_class_balance.png")
    plt.close()

    # 4. Text Length Distribution (KDE Plot)
    # Calculate lengths
    df['body_len'] = df['body'].fillna('').astype(str).apply(len)
    
    # Cap at 10k for readability (cutoff intense outliers even within 30k)
    plot_df = df[df['body_len'] < 10000]
    
    plt.figure(figsize=(10, 6))
    sns.kdeplot(data=plot_df, x='body_len', hue='label', fill=True, common_norm=False, palette=['blue', 'red'], alpha=0.4)
    plt.title('Distribution of Email Body Lengths (Kernel Density Estimate)', weight='bold')
    plt.xlabel('Character Count (Truncated view < 10k)')
    plt.ylabel('Density')
    plt.legend(title='Class', labels=['Phishing', 'Legitimate'])
    plt.grid(True, alpha=0.3)
    plt.savefig(f"{OUTPUT_DIR}/body_length_kde.png")
    plt.savefig("figures/body_length_kde.png")
    plt.close()

    # 5. Source Contribution (High Level)
    # Group sources into categories for cleaner plot
    def simplify_source(s):
        s = str(s).lower()
        if 'vesta' in s or 'olta' in s: return 'OLTA-TR (Novel)'
        if 'trec' in s: return 'TREC (Academic)'
        if 'nazario' in s: return 'Nazario (Phishing)'
        if 'nigerian' in s: return 'Nigerian Fraud'
        return 'Other'
    
    df['source_category'] = df['source'].apply(simplify_source)
    source_counts = df['source_category'].value_counts()
    
    plt.figure(figsize=(10, 6))
    sns.barplot(x=source_counts.values, y=source_counts.index, palette='viridis')
    plt.title('Dataset Contribution by Source Category', weight='bold')
    plt.xlabel('Number of Emails')
    plt.grid(axis='x', alpha=0.3)
    plt.savefig(f"{OUTPUT_DIR}/source_contribution.png")
    plt.savefig("figures/source_contribution.png")
    plt.close()

if __name__ == "__main__":
    plot_vesta_breakdown()
    plot_global_stats()
    print(f"Plots saved to {OUTPUT_DIR}/ and figures/")

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os
import numpy as np

# Style Configuration for Academic look
sns.set_theme(style="whitegrid", context="paper", font_scale=1.1)
plt.rcParams['font.family'] = 'sans-serif' 
plt.rcParams['figure.dpi'] = 300
plt.rcParams['savefig.bbox'] = 'tight'

OUTPUT_DIR = 'thesis_plots_v2'
if not os.path.exists(OUTPUT_DIR):
    os.makedirs(OUTPUT_DIR)

# Hardcoded OLTA-TR stats
OLTA_TR_PHISHING = {
    'Scarcity': 1593, 'Consistency': 1592, 'Reciprocity': 1590,
    'Liking': 1582, 'Social Proof': 1576, 'Authority': 1575, 'Unity': 1574
}
OLTA_TR_LEGIT = {
    'Education': 1444, 'Defense': 1374, 'Finance': 1329,
    'Public Sector': 1180, 'Technology': 1178, 'Retail': 718
}

def generate_dashboard():
    print("Loading meajor_clean.csv...")
    try:
        csv_path = 'meajor_clean.csv'
        if not os.path.exists(csv_path):
            csv_path = 'datasets/final/meajor_clean.csv'
        df = pd.read_csv(csv_path, usecols=['label', 'language'])
    except Exception as e:
        print(f"Error loading main dataset: {e}")
        return

    # Create 2x2 Grid
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    fig.suptitle('Thesis Dataset Comprehensive Overview', fontsize=16, fontweight='bold')

    # 1. Global Class Balance (Top Left)
    ax1 = axes[0, 0]
    counts = df['label'].value_counts()
    labels = [f'Phishing\n({counts[1]:,})', f'Legitimate\n({counts[0]:,})']
    colors = ['#ff9999', '#66b3ff']
    
    ax1.pie(counts, labels=labels, colors=colors, autopct='%1.1f%%', startangle=90, pctdistance=0.6, explode=(0.05, 0))
    center_circle = plt.Circle((0,0),0.70,fc='white')
    ax1.add_artist(center_circle)
    ax1.set_title('(A) Global Class Distribution', fontweight='bold')

    # 2. Language Distribution (Top Right)
    ax2 = axes[0, 1]
    # Normalize language: merge 'en;en' into 'en'
    df['language'] = df['language'].replace('en;en', 'en')
    lang_counts = df['language'].value_counts().head(5)
    # Highlight TR
    clrs = ['grey' if (x != 'tr') else 'red' for x in lang_counts.index]
    
    sns.barplot(x=lang_counts.index, y=lang_counts.values, palette=clrs, ax=ax2)
    ax2.set_title('(B) Top 5 Languages (TR Highlighted)', fontweight='bold')
    ax2.set_ylabel('Number of Samples')
    ax2.grid(axis='y', linestyle='--', alpha=0.7)
    
    # Add counts on bars
    for i, v in enumerate(lang_counts.values):
         ax2.text(i, v + 500, f"{v:,}", ha='center', fontsize=9)

    # 3. OLTA-TR Phishing Principles (Bottom Left)
    ax3 = axes[1, 0]
    principles = list(OLTA_TR_PHISHING.keys())
    counts = list(OLTA_TR_PHISHING.values())
    sorted_idx = np.argsort(counts)
    principles = [principles[i] for i in sorted_idx]
    counts = [counts[i] for i in sorted_idx]
    
    bars = ax3.barh(principles, counts, color=sns.color_palette("Reds_d", n_colors=len(counts)))
    ax3.set_title('(C) OLTA-TR Synthetic Phishing Tactics (Cialdini)', fontweight='bold')
    ax3.set_xlabel('Count')
    ax3.grid(axis='x', linestyle='--', alpha=0.7)
    # Add labels
    for bar in bars:
        width = bar.get_width()
        ax3.text(width - 200, bar.get_y() + bar.get_height()/2, f'{int(width)}', 
                 va='center', color='white', fontweight='bold', fontsize=9)

    # 4. OLTA-TR Legit Sectors (Bottom Right)
    ax4 = axes[1, 1]
    sectors = list(OLTA_TR_LEGIT.keys())
    counts = list(OLTA_TR_LEGIT.values())
    sorted_idx = np.argsort(counts)
    sectors = [sectors[i] for i in sorted_idx]
    counts = [counts[i] for i in sorted_idx]

    bars = ax4.barh(sectors, counts, color=sns.color_palette("Greens_d", n_colors=len(counts)))
    ax4.set_title('(D) OLTA-TR Legitimate Sectors', fontweight='bold')
    ax4.set_xlabel('Count')
    ax4.grid(axis='x', linestyle='--', alpha=0.7)
    
    for bar in bars:
        width = bar.get_width()
        ax4.text(width + 20, bar.get_y() + bar.get_height()/2, f'{int(width)}', 
                 va='center', fontweight='bold', fontsize=9)

    plt.tight_layout(rect=[0, 0.03, 1, 0.95]) # Adjust for suptitle
    
    save_path = f"{OUTPUT_DIR}/dataset_dashboard.png"
    plt.savefig(save_path)
    print(f"Dashboard saved to {save_path}")
    
    # Also save directly to figures/dataset_dashboard.png for LaTeX reference
    figures_save_path = "figures/dataset_dashboard.png"
    if not os.path.exists("figures"):
        os.makedirs("figures")
    plt.savefig(figures_save_path)
    print(f"Dashboard also saved to {figures_save_path}")

if __name__ == "__main__":
    generate_dashboard()

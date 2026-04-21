import matplotlib.pyplot as plt
import matplotlib.patches as patches
import seaborn as sns
import pandas as pd
import os
import numpy as np
from adjustText import adjust_text

data = [
    # Encoders
    {"Model": "distilbert-turkish", "VRAM (GB)": 0.28, "Latency (s)": 99.3, "Paradigm": "Encoder-Only"},
    {"Model": "bert-base-turkish", "VRAM (GB)": 0.44, "Latency (s)": 174.6, "Paradigm": "Encoder-Only"},
    {"Model": "SindBERT_base", "VRAM (GB)": 0.49, "Latency (s)": 183.4, "Paradigm": "Encoder-Only"},
    {"Model": "mmBERT-small", "VRAM (GB)": 0.55, "Latency (s)": 281.0, "Paradigm": "Encoder-Only"},
    {"Model": "ModernBERT-base", "VRAM (GB)": 0.58, "Latency (s)": 305.8, "Paradigm": "Encoder-Only"},
    {"Model": "TabiBERT", "VRAM (GB)": 0.58, "Latency (s)": 329.3, "Paradigm": "Encoder-Only"},
    {"Model": "mDeBERTa-v3", "VRAM (GB)": 0.58, "Latency (s)": 273.7, "Paradigm": "Encoder-Only"},
    {"Model": "xlm-roberta-base", "VRAM (GB)": 1.06, "Latency (s)": 177.9, "Paradigm": "Encoder-Only"},
    {"Model": "mmBERT-base", "VRAM (GB)": 1.17, "Latency (s)": 299.9, "Paradigm": "Encoder-Only"},
    {"Model": "SindBERT_large", "VRAM (GB)": 1.36, "Latency (s)": 474.2, "Paradigm": "Encoder-Only"},
    {"Model": "ModernBERT-large", "VRAM (GB)": 1.51, "Latency (s)": 593.8, "Paradigm": "Encoder-Only"},
    
    # Decoders (Gen)
    {"Model": "SmolLM-135M", "VRAM (GB)": 0.25, "Latency (s)": 14500.7, "Paradigm": "Decoder-Only (Gen)"},
    {"Model": "granite-4.0-350m", "VRAM (GB)": 0.64, "Latency (s)": 5527.0, "Paradigm": "Decoder-Only (Gen)"},
    {"Model": "Qwen2.5-0.5B", "VRAM (GB)": 0.90, "Latency (s)": 7053.6, "Paradigm": "Decoder-Only (Gen)"},
    {"Model": "Qwen3-0.6B", "VRAM (GB)": 1.36, "Latency (s)": 10780.1, "Paradigm": "Decoder-Only (Gen)"},
    {"Model": "TinyLlama-1.1B", "VRAM (GB)": 2.00, "Latency (s)": 5291.3, "Paradigm": "Decoder-Only (Gen)"},
    {"Model": "gemma-3-1b", "VRAM (GB)": 1.83, "Latency (s)": 8365.6, "Paradigm": "Decoder-Only (Gen)"},
    {"Model": "Llama-3.2-1B", "VRAM (GB)": 2.25, "Latency (s)": 4205.5, "Paradigm": "Decoder-Only (Gen)"},
    {"Model": "Phi-3-mini", "VRAM (GB)": 2.93, "Latency (s)": 7120.6, "Paradigm": "Decoder-Only (Gen)"},
    {"Model": "Qwen3.5-2B", "VRAM (GB)": 3.43, "Latency (s)": 8628.2, "Paradigm": "Decoder-Only (Gen)"},
    {"Model": "Kumru-2B", "VRAM (GB)": 4.37, "Latency (s)": 5121.4, "Paradigm": "Decoder-Only (Gen)"},

    # Hybrid 
    {"Model": "Falcon-H1-Tiny", "VRAM (GB)": 1.00, "Latency (s)": 11863.4, "Paradigm": "Hybrid / SSM"},
    {"Model": "LFM2.5-1.2B", "VRAM (GB)": 2.17, "Latency (s)": 2448.9, "Paradigm": "Hybrid / SSM"},
]

df = pd.DataFrame(data)

fig, ax = plt.subplots(figsize=(11, 7))
sns.set_theme(style="whitegrid")

# Main Plot
sns.scatterplot(
    data=df, 
    x="VRAM (GB)", 
    y="Latency (s)", 
    hue="Paradigm", 
    style="Paradigm",
    s=120, 
    palette={"Encoder-Only": "#2ca02c", "Decoder-Only (Gen)": "#1f77b4", "Hybrid / SSM": "#ff7f0e"},
    markers={"Encoder-Only": "o", "Decoder-Only (Gen)": "X", "Hybrid / SSM": "s"},
    edgecolor="black",
    linewidth=0.5,
    alpha=0.85,
    zorder=3,
    ax=ax
)

# Highlight Threshold Zone
rect = patches.Rectangle((-0.1, -100), 1.7, 750, linewidth=2, edgecolor='#2ca02c', facecolor='#2ca02c', alpha=0.12, linestyle='--', zorder=1)
ax.add_patch(rect)

# -----------------
# INSET ZOOM PLOT
# Pushed to extreme EN SAG (FAR RIGHT) [X: ~4 to 5.5], Y: [~8000 to ~14000]
# -----------------
axins = ax.inset_axes([0.66, 0.55, 0.33, 0.40])

df_enc = df[df['Paradigm'] == "Encoder-Only"]

sns.scatterplot(
    data=df_enc, 
    x="VRAM (GB)", 
    y="Latency (s)", 
    color="#2ca02c",
    marker="o",
    s=120, 
    edgecolor="black",
    linewidth=0.5,
    alpha=0.9,
    ax=axins,
    zorder=3
)

axins.set_xlim(-0.05, 1.65)
axins.set_ylim(-30, 650)
axins.set_xlabel('')
axins.set_ylabel('')
axins.tick_params(axis='both', which='major', labelsize=7)
# Fixed Title to Single Line
axins.set_title("Magnified Optimal Edge Zone", fontsize=9, fontweight="bold", color="#1c691c")

# Label Encoders ONLY in the inset with explicit annotations and forced arrows
for i, row in df_enc.iterrows():
    m = row['Model']
    x = row['VRAM (GB)']
    y = row['Latency (s)']
    
    if m == 'distilbert-turkish':
        dx, dy = -0.05, 10
        ha, va = 'right', 'bottom'
    elif m == 'bert-base-turkish':
        dx, dy = -0.04, 10
        ha, va = 'right', 'bottom'
    elif m == 'SindBERT_base':
        dx, dy = 0.04, -10
        ha, va = 'left', 'top'
    elif m == 'mmBERT-small':
        dx, dy = -0.05, 0
        ha, va = 'right', 'center'
    elif m == 'ModernBERT-base':
        dx, dy = 0.05, 0
        ha, va = 'left', 'center'
    elif m == 'TabiBERT':
        dx, dy = -0.04, 15
        ha, va = 'right', 'bottom'
    elif m == 'mDeBERTa-v3':
        dx, dy = 0.04, -15
        ha, va = 'left', 'top'
    elif m == 'xlm-roberta-base':
        dx, dy = 0, -25
        ha, va = 'center', 'top'
    elif m == 'mmBERT-base':
        dx, dy = 0.05, 10
        ha, va = 'left', 'bottom'
    elif m == 'SindBERT_large':
        dx, dy = -0.06, 15
        ha, va = 'right', 'bottom'
    elif m == 'ModernBERT-large':
        dx, dy = -0.05, -15
        ha, va = 'right', 'top'
    else:
        dx, dy = 0.05, 10
        ha, va = 'left', 'bottom'
        
    axins.annotate(m, xy=(x, y), xytext=(x+dx, y+dy),
                   fontsize=5.5, color="#1c691c", fontweight="bold",
                   ha=ha, va=va,
                   arrowprops=dict(arrowstyle='-', color='gray', lw=0.4, alpha=0.9))

# Draw bounding box lines connecting zoomed and main plotreflection
ax.indicate_inset_zoom(axins, edgecolor="black", linewidth=1.5, alpha=0.2)

# -----------------
# Label Decoders in the main plot
# -----------------
df_dec = df[df['Paradigm'] != "Encoder-Only"]
texts_main = []
for i, row in df_dec.iterrows():
    c = "#1f77b4" if "Decoder" in row['Paradigm'] else "#ff7f0e"
    # Radically spawn labels to the bottom-left so the scatter point is completely unoccluded
    t = ax.text(row['VRAM (GB)'] - 0.1, row['Latency (s)'] - 350, row['Model'], 
                fontsize=8, color=c, ha='right', va='top')
    texts_main.append(t)

# Prevent overlap in main plot with strong point repulsion
adjust_text(texts_main, ax=ax, force_points=(1.5, 2.0),
            arrowprops=dict(arrowstyle='-', color='gray', lw=0.6, alpha=0.8))

ax.annotate('Extreme Inference Drag', xy=(0.25, 14500), xytext=(0.9, 14200),
            arrowprops=dict(facecolor='gray', shrink=0.05, width=1.5, headwidth=6),
            fontsize=8, fontweight='bold', color='#b41f3d')

# Axis and Font Adjustments
ax.set_title("Hardware Economics: Deployment Threshold Zoning (Mixed Dataset)", fontsize=13, fontweight="bold", pad=15)
ax.set_xlabel("Maximum VRAM Allocation (GB)", fontsize=10, fontweight="bold")
ax.set_ylabel("Inference Latency (Seconds)", fontsize=10, fontweight="bold")

# Extremely lowered font size for axis ticks (fontsize=7)
ax.set_yticks(np.arange(0, 15001, 1000))
ax.set_yticklabels(np.arange(0, 15001, 1000), fontsize=7)

# Extended X limit significantly to 5.8 to make room on the far right
ax.set_xticks(np.arange(0, 5.6, 0.5))
ax.set_xticklabels(np.arange(0, 5.6, 0.5), fontsize=7)
ax.set_ylim(-500, 15500)
ax.set_xlim(-0.2, 5.8)

ax.legend(title="Architecture Type", title_fontsize='9', fontsize='8', loc='lower right')
ax.grid(True, linestyle="--", alpha=0.6, zorder=0)
axins.grid(True, linestyle=":", alpha=0.4, zorder=0)

plt.tight_layout()
os.makedirs("figures", exist_ok=True)
plt.savefig("figures/vram_vs_latency_zone.png", dpi=300, bbox_inches='tight', pad_inches=0.1)
print("Zone graph generated successfully.")

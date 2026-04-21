import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import os
import numpy as np
from adjustText import adjust_text

# Hardcoded data extracted from Chapter 4 tables (Mixed Dataset)
data = [
    # Encoders
    {"Model": "mmBERT-base", "VRAM (GB)": 1.17, "Latency (s)": 299.9, "Paradigm": "Encoder-Only"},
    {"Model": "ModernBERT-large", "VRAM (GB)": 1.51, "Latency (s)": 593.8, "Paradigm": "Encoder-Only"},
    {"Model": "mmBERT-small", "VRAM (GB)": 0.55, "Latency (s)": 281.0, "Paradigm": "Encoder-Only"},
    {"Model": "ModernBERT-base", "VRAM (GB)": 0.58, "Latency (s)": 305.8, "Paradigm": "Encoder-Only"},
    {"Model": "SindBERT_large", "VRAM (GB)": 1.36, "Latency (s)": 474.2, "Paradigm": "Encoder-Only"},
    {"Model": "SindBERT_base", "VRAM (GB)": 0.49, "Latency (s)": 183.4, "Paradigm": "Encoder-Only"},
    {"Model": "TabiBERT", "VRAM (GB)": 0.58, "Latency (s)": 329.3, "Paradigm": "Encoder-Only"},
    {"Model": "distilbert-turkish", "VRAM (GB)": 0.28, "Latency (s)": 99.3, "Paradigm": "Encoder-Only"},
    {"Model": "xlm-roberta-base", "VRAM (GB)": 1.06, "Latency (s)": 177.9, "Paradigm": "Encoder-Only"},
    {"Model": "bert-base-turkish", "VRAM (GB)": 0.44, "Latency (s)": 174.6, "Paradigm": "Encoder-Only"},
    {"Model": "mDeBERTa-v3", "VRAM (GB)": 0.58, "Latency (s)": 273.7, "Paradigm": "Encoder-Only"},
    
    # Decoders (LoRA Fine-Tuned Mixed)
    {"Model": "Llama-3.2-1B", "VRAM (GB)": 2.25, "Latency (s)": 4205.5, "Paradigm": "Decoder-Only (Gen)"},
    {"Model": "Qwen3.5-2B", "VRAM (GB)": 3.43, "Latency (s)": 8628.2, "Paradigm": "Decoder-Only (Gen)"},
    {"Model": "Qwen2.5-0.5B", "VRAM (GB)": 0.90, "Latency (s)": 7053.6, "Paradigm": "Decoder-Only (Gen)"},
    {"Model": "Qwen3-0.6B", "VRAM (GB)": 1.36, "Latency (s)": 10780.1, "Paradigm": "Decoder-Only (Gen)"},
    {"Model": "TinyLlama-1.1B", "VRAM (GB)": 2.00, "Latency (s)": 5291.3, "Paradigm": "Decoder-Only (Gen)"},
    {"Model": "gemma-3-1b", "VRAM (GB)": 1.83, "Latency (s)": 8365.6, "Paradigm": "Decoder-Only (Gen)"},
    {"Model": "Kumru-2B", "VRAM (GB)": 4.37, "Latency (s)": 5121.4, "Paradigm": "Decoder-Only (Gen)"},
    {"Model": "Phi-3-mini", "VRAM (GB)": 2.93, "Latency (s)": 7120.6, "Paradigm": "Decoder-Only (Gen)"},
    {"Model": "SmolLM-135M", "VRAM (GB)": 0.25, "Latency (s)": 14500.7, "Paradigm": "Decoder-Only (Gen)"},
    {"Model": "granite-4.0-350m", "VRAM (GB)": 0.64, "Latency (s)": 5527.0, "Paradigm": "Decoder-Only (Gen)"},
    
    # Hybrid / SSM
    {"Model": "Falcon-H1-Tiny", "VRAM (GB)": 1.00, "Latency (s)": 11863.4, "Paradigm": "Hybrid / SSM"},
    {"Model": "LFM2.5-1.2B", "VRAM (GB)": 2.17, "Latency (s)": 2448.9, "Paradigm": "Hybrid / SSM"},
]

df = pd.DataFrame(data)

plt.figure(figsize=(11, 7))
sns.set_theme(style="whitegrid")

# Create scatter plot
ax = sns.scatterplot(
    data=df, 
    x="VRAM (GB)", 
    y="Latency (s)", 
    hue="Paradigm", 
    style="Paradigm",
    s=150, 
    palette={"Encoder-Only": "#2ca02c", "Decoder-Only (Gen)": "#1f77b4", "Hybrid / SSM": "#ff7f0e"},
    markers={"Encoder-Only": "o", "Decoder-Only (Gen)": "X", "Hybrid / SSM": "s"},
    edgecolor="black",
    linewidth=0.5,
    alpha=0.85
)

plt.title("Hardware Economics: Peak VRAM vs. Inference Latency (Mixed Dataset)", fontsize=14, fontweight="bold", pad=15)
plt.xlabel("Maximum VRAM Allocation (GB)", fontsize=12, fontweight="bold")
plt.ylabel("Inference Latency (Seconds)", fontsize=12, fontweight="bold")

# Y-Axis detail
plt.yticks(np.arange(0, 15001, 1000), fontsize=9)
plt.xticks(np.arange(0, 5.1, 0.5), fontsize=9)
plt.ylim(-500, 15300)
plt.xlim(-0.2, 4.8)

# Add text labels for all models and use adjustText to prevent overlap
texts = []
for i, row in df.iterrows():
    c = "#2ca02c" if row['Paradigm'] == "Encoder-Only" else ("#1f77b4" if row['Paradigm'] == "Decoder-Only (Gen)" else "#ff7f0e")
    fw = "bold" if row['Paradigm'] == "Encoder-Only" else "normal"
    t = plt.text(row['VRAM (GB)'], row['Latency (s)'], row['Model'], fontsize=7, color=c, fontweight=fw)
    texts.append(t)

# Automatically adjust text positions to prevent overlap
adjust_text(texts, arrowprops=dict(arrowstyle='-', color='gray', lw=0.5))

ax.legend(title="Architecture Type", title_fontsize='11', fontsize='10', loc='center right')

plt.tight_layout()
os.makedirs("figures", exist_ok=True)
plt.savefig("figures/vram_vs_latency_scatter.png", dpi=300, bbox_inches='tight')
print("Graph generated at figures/vram_vs_latency_scatter.png")

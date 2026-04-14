import json, glob, os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd

# We run this from scripts/analysis
files = glob.glob('../../reports/evaluation/**/*.json', recursive=True)
data_list = []

for file in files:
    try:
        with open(file, 'r') as jf:
            d = json.load(jf)
        mname = d.get('model_id', os.path.basename(file).split('_')[0]).split('/')[-1]
        phase = "Base" if "base" in file else "Fine-Tuned"
        ds = d.get('dataset', 'Mixed').title()
        mets = d.get("metrics", d.get("test_metrics", d))
        perf = d.get("performance", d.get("test_metrics", d))
        
        acc = float(mets.get('accuracy') or mets.get('eval_accuracy') or 0.0)
        f1 = float(mets.get('f1_score') or mets.get('eval_f1') or 0.0)
        ferr = int(mets.get('format_errors') or 0)
        
        # safely parse vram/latency
        v_raw = perf.get('max_vram_allocated_gb')
        vram = float(v_raw) if v_raw is not None else 0.0
        
        l_raw = perf.get('total_inference_time_sec') or perf.get('eval_runtime')
        lat = float(l_raw) if l_raw is not None else 0.0
        
        ptype = "Encoder" if "encoder_only" in file.replace('\\', '/') else "Decoder"
        
        if f1 > 0:
            data_list.append({"Model": mname, "Phase": phase, "Dataset": ds, "Type": ptype, "F1": f1, "Errors": ferr, "Latency": lat, "VRAM": vram})
    except Exception as e:
        pass

df = pd.DataFrame(data_list)
if df.empty:
    print("No evaluation data parsed.")
    exit()

sns.set_theme(style="whitegrid")
os.makedirs("../../thesis_assets/results", exist_ok=True)

# 1. Latency vs F1-Score Scatter Plot
plt.figure(figsize=(10,6))
mixed_df = df[(df['Dataset'] == 'Mixed') & (df['Phase'] == 'Fine-Tuned') | ((df['Dataset'] == 'Mixed') & (df['Type'] == 'Encoder'))] 
sns.scatterplot(data=mixed_df, x="Latency", y="F1", hue="Type", style="Type", s=200, palette=["#e74c3c", "#3498db"])
plt.title("SOC Economics: Inference Latency vs F1-Score", fontsize=16, fontweight='bold')
plt.xlabel("Total Inference Time (Seconds)", fontsize=13)
plt.ylabel("F1-Score", fontsize=13)
plt.tight_layout()
plt.savefig("../../thesis_assets/results/latency_vs_f1.png", dpi=300)
plt.close()

# 2. Format Errors Chart
plt.figure(figsize=(11,6))
err_df = df[(df['Type'] == 'Decoder') & (df['Dataset'] == 'Mixed')]
# Grab worst offenders
err_df = err_df.sort_values(by='Errors', ascending=False)
sns.barplot(data=err_df, x="Errors", y="Model", hue="Phase", palette="flare")
plt.title("API Integration Fragility: Format Error Persistence (Generative Models)", fontsize=16, fontweight='bold')
plt.xlabel("Total Formatting Errors (Out of 17,340 samples)", fontsize=13)
plt.ylabel("Generative Architecture", fontsize=13)
plt.tight_layout()
plt.savefig("../../thesis_assets/results/format_errors.png", dpi=300)
plt.close()

# 3. Model VRAM Requirements Bar Chart
plt.figure(figsize=(11,6))
top_models = df[(df['Dataset'] == 'Turkish')].sort_values(by='F1', ascending=False).groupby('Model').first().reset_index()
top_models = top_models.sort_values(by='VRAM', ascending=True).head(12)
sns.barplot(data=top_models, x="VRAM", y="Model", hue="Type", palette="viridis")
plt.title("Hardware Economics: Peak VRAM Allocation (Top Models)", fontsize=16, fontweight='bold')
plt.xlabel("Max VRAM Allocated (GB)", fontsize=13)
plt.ylabel("Architecture", fontsize=13)
plt.tight_layout()
plt.savefig("../../thesis_assets/results/vram_distribution.png", dpi=300)
plt.close()

print("Plots successfully rendered into thesis_assets/results!")

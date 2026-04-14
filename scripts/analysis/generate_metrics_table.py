import json
import glob
import os

files = glob.glob('reports/evaluation/**/*.json', recursive=True)

decoder_base = []
decoder_ft = []
encoder_all = []

for file in files:
    try:
        with open(file, 'r') as jf:
            data = json.load(jf)
            
        model_name = data.get('model_id', os.path.basename(file).split('_')[0]).split('/')[-1].replace('_', '\\_')
        dataset = data.get('dataset', 'UNK').title()
        
        metrics = data.get("metrics", data.get("test_metrics", data))
        perf = data.get("performance", data.get("test_metrics", data))
        
        acc = float(metrics.get('accuracy') or metrics.get('eval_accuracy') or 0.0)
        f1 = float(metrics.get('f1_score') or metrics.get('eval_f1') or 0.0)
        errs = int(metrics.get('format_errors') or 0)
        
        vram_raw = perf.get('max_vram_allocated_gb')
        vram = float(vram_raw) if vram_raw is not None else 0.0
        
        lat_raw = perf.get('total_inference_time_sec') or perf.get('eval_runtime')
        latency = float(lat_raw) if lat_raw is not None else 0.0
        
        row = (model_name, dataset, acc, f1, errs, vram, latency)
        
        path_str = file.replace('\\', '/')
        if 'decoder_only' in path_str:
            if 'base' in path_str.split('/'):
                decoder_base.append(row)
            else:
                decoder_ft.append(row)
        elif 'encoder_only' in path_str:
            encoder_all.append(row)
    except Exception as e:
        pass

decoder_base.sort(key=lambda x: x[3], reverse=True)
decoder_ft.sort(key=lambda x: x[3], reverse=True)
encoder_all.sort(key=lambda x: x[3], reverse=True)

def generate_table_tex(rows, caption, label):
    if not rows: return ""
    best_acc = max(r[2] for r in rows)
    best_f1 = max(r[3] for r in rows)
    best_errs = min(r[4] for r in rows)
    valid_vrams = [r[5] for r in rows if r[5] > 0]
    best_vram = min(valid_vrams) if valid_vrams else 0
    valid_lats = [r[6] for r in rows if r[6] > 0]
    best_lat = min(valid_lats) if valid_lats else 0

    t = "\\begin{table}[H]\n\\centering\n\\resizebox{\\textwidth}{!}{\\begin{tabular}{|l|c|c|c|c|c|c|}\n\\hline\n"
    t += "Model & Dataset & Acc. & F1-Score & Fmt. Err. & VRAM (GB) & Latency (s) \\\\\n\\hline\n"
        
    for r in rows:
        acc_str = f"\\textbf{{{r[2]:.4f}}}" if r[2] == best_acc else f"{r[2]:.4f}"
        f1_str = f"\\textbf{{{r[3]:.4f}}}" if r[3] == best_f1 else f"{r[3]:.4f}"
        errs_str = f"\\textbf{{{r[4]}}}" if r[4] == best_errs else f"{r[4]}"
        vram_str = f"\\textbf{{{r[5]:.2f}}}" if r[5] == best_vram and r[5] > 0 else f"{r[5]:.2f}"
        lat_str = f"\\textbf{{{r[6]:.1f}}}" if r[6] == best_lat and r[6] > 0 else f"{r[6]:.1f}"
        t += f"{r[0][:30]} & {r[1]} & {acc_str} & {f1_str} & {errs_str} & {vram_str} & {lat_str} \\\\\n"
    
    t += "\\hline\n\\end{tabular}}\n"
    t += f"\\caption{{{caption}}}\n\\label{{{label}}}\n"
    t += "\\end{table}\n"
    return t

with open("metrics_table.tex", "w") as f:
    f.write(generate_table_tex(decoder_base, "Generative Models: Zero-Shot (Base) Performance", "tab:decoder_base"))
    f.write("\n")
    f.write(generate_table_tex(decoder_ft, "Generative Models: LoRA Fine-Tuned Performance", "tab:decoder_ft"))
    f.write("\n")
    f.write(generate_table_tex(encoder_all, "Encoder-Only Sequence Classification Models Performance", "tab:encoder_all"))

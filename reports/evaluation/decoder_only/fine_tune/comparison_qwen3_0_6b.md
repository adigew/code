# Qwen3-0.6B: Zero-Shot vs. Fine-Tuning Comparison

This document summarizes the performance of the `Qwen/Qwen3-0.6B` model on the phishing classification task, comparing its baseline (zero-shot) performance against its fine-tuned (LoRA) state. Both evaluations were run using 4-bit `nf4` quantization and a standardized sequence length of 768 tokens to ensure fair comparison.

## 1. Mixed Dataset Performance (Turkish + English)

| Metric | Zero-Shot (Baseline) | Fine-Tuned (LoRA) | Change |
| :--- | :--- | :--- | :--- |
| **Accuracy** | 0.4815 | **0.9855** |  +0.5040 (▲ 104%) |
| **F1 Score** | 0.6473 | **0.9813** |  +0.3340 (▲ 51%) |
| **Format Errors**| 3,966 (22.8%) | **12,858 (74.1%)** |  +8,892 (Massive Increase) |
| **Latency** | ~79 mins | *~179 mins* | Significantly Slower (Due to long generation) |
| **VRAM Usage**| 1.39 GB | 1.36 GB | Negligible change |

**Analysis (Mixed):**
The fine-tuning process resulted in excellent predictive accuracy on the *valid* responses (jumping to 98.5%). However, Qwen3-0.6B exhibited a catastrophic failure in format adherence. Post fine-tuning, the model ignored the "Provide ONLY the number 1 or 0" instruction on **74.1%** of the dataset, instead generating long, explanatory text. Because it generated so much extra text instead of stopping after one token, the evaluation latency more than doubled.

---

## 2. Turkish Dataset Performance

| Metric | Zero-Shot (Baseline) | Fine-Tuned (LoRA) | Change |
| :--- | :--- | :--- | :--- |
| **Accuracy** | 0.5505 | **0.9874** |  +0.4369 (▲ 79%) |
| **F1 Score** | 0.7088 | **0.9851** |  +0.2763 (▲ 38%) |
| **Format Errors**| 21 (0.7%) | **714 (24.8%)** |  +693 (Significant Increase) |
| **Latency** | ~12 mins | *~38 mins* | Significantly Slower |
| **VRAM Usage**| 1.39 GB | 1.36 GB | Negligible change |

**Analysis (Turkish):**
Unlike previous models (like Gemma-3 or Phi-3) which achieved near-perfect format adherence on the purely Turkish dataset, Qwen3-0.6B still failed the formatting constraint on nearly **25%** of the Turkish emails. While the underlying accuracy of its detections remains stellar (98.7%), its inability to suppress generating explanations makes it problematic for automated pipelines without aggressive parsing.

---

## Conclusion & Thesis Implications

1. **The Alignment Trap (Format Resistance)**: Qwen3-0.6B presents a fascinating case study for the thesis. While older or slightly different models (like Qwen2.5-0.5B-Instruct) adapted beautifully to producing a single binary Output (0 or 1), this highly conversational base model completely rejected the constraint after fine-tuning. This suggests that the foundational alignment of Qwen3 is so heavily weighted toward "helpful, detailed assistance" that a simple 1-epoch LoRA training is insufficient to overwrite its desire to speak in full sentences.
2. **Predictive Capability vs. Output Usability**: The model is incredibly smart—when we parse its long-winded answers, it correctly identifies phishing ~98.5% of the time, directly competing with models 3x its size. But its *usability* in a programmatic pipeline is severely compromised by the 3x increase in inference time (caused by generating unnecessary tokens) and the need for complex Regex to extract the actual prediction.
3. **VRAM Efficiency**: At an astonishing **1.36 GB** of VRAM usage, Qwen3-0.6B remains one of the absolute lightest models tested. It represents a raw powerhouse of knowledge compressed into a tiny space, albeit one that is currently "too chatty" for its own good.

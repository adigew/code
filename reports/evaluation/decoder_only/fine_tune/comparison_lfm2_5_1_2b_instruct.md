# LFM2.5-1.2B-Instruct: Zero-Shot vs. Fine-Tuning Comparison

This document summarizes the performance of `LiquidAI/LFM2.5-1.2B-Instruct` on the phishing classification task. As a hybrid Liquid Neural Network / SSM architecture, it offers a fascinating comparative case study against traditional Attention-based Transformers (like Llama, Qwen, and Kumru). Both evaluations were run using 4-bit `nf4` quantization and a standardized sequence length of 768 tokens.

## 1. Mixed Dataset Performance (Turkish + English)

| Metric | Zero-Shot (Baseline) | Fine-Tuned (LoRA) | Change |
| :--- | :--- | :--- | :--- |
| **Accuracy** | 0.5638 | **0.9679** |  +0.4041 (▲ 71%) |
| **F1 Score** | 0.2943 | **0.9571** |  +0.6628 (▲ 225%) |
| **Format Errors**| 3,971 (22.9%) | **6,257 (36.0%)** |  +2,286 (Significant Increase) |
| **Latency** | ~25 mins | *~40 mins* | +15 mins |
| **VRAM Usage**| 2.14 GB | 2.16 GB | Minor Increase |

**Analysis (Mixed):**
The hybrid model successfully learned the classification task, jumping to roughly 96.8% accuracy. However, unlike traditional Transformers which generally improved or held steady in their formatting obedience after Fine-Tuning, LFM's format errors drastically **increased** from 22.9% to 36.0%. It struggled significantly more than Qwen or Llama to suppress explanations and output strictly "0" or "1". Furthermore, its 95.7% F1 Score falls short of the ~98.9% ceiling established by standard Transformers.

---

## 2. Turkish Dataset Performance

| Metric | Zero-Shot (Baseline) | Fine-Tuned (LoRA) | Change |
| :--- | :--- | :--- | :--- |
| **Accuracy** | 0.4549 | **0.9508** |  +0.4959 (▲ 109%) |
| **F1 Score** | 0.0335 | **0.9356** |  +0.9021 (▲ 2692%) |
| **Format Errors**| 11 (0.3%) | **735 (25.6%)** |  +724 (Massive Increase) |
| **Latency** | ~2.7 mins | *~6.4 mins* | +3.7 mins |
| **VRAM Usage**| 2.14 GB | 2.16 GB | Minor Increase |

**Analysis (Turkish):**
On the purely Turkish dataset, the instruction-following failure of the LoRA tuning becomes glaringly obvious. While the Zero-Shot model only made 11 format errors, the Fine-Tuned model hallucinated explanations on 735 instances (a 25.6% format failure rate). In stark contrast, Kumru-2B had a 0.2% failure rate here. Its final F1 score of 93.5% on Turkish is the lowest we have seen among fine-tuned Generative models so far.

---

## Conclusion & Thesis Implications

1. **Efficiency Champion:** The Liquid architecture is incredibly fast and memory-efficient. At **2.16 GB** of VRAM, running on 17,000+ mixed emails took only ~40 minutes, making it functionally twice as fast at inference as 2B-parameter Transformers, with a negligible memory footprint.
2. **LoRA Compatibility/Formatting Struggle:** The thesis must highlight that standard LoRA fine-tuning applied to the linear layers of an SSM/Liquid model did not rein in "Explanation Bias." In fact, it worsened the model's format adherence across both languages. This suggests the attention-free or hybrid mechanisms in LFMs require full fine-tuning or novel adapter methods to strictly follow systemic formatting constraints.
3. **Accuracy Ceiling:** The 95.7% (Mixed) and 93.5% (Turkish) F1 scores indicate that while competent, the Liquid 1.2B model cannot yet match the ~99% generative accuracy ceiling of classic Attention-based architectures.

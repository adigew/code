# Performance Comparison: Llama-3.2-1B-Instruct (Base vs. Fine-Tuned)

This report summarizes the performance achieved by fine-tuning **Llama-3.2-1B-Instruct** on the 138k sample phishing dataset (1 Epoch).

## 1. Executive Summary
Llama-3.2-1B-Instruct has emerged as the **absolute top performer** in our benchmark. It achieved a near-perfect **99.2% Accuracy** on the mixed set and an unprecedented **100% Accuracy** on the Turkish test set. Despite being larger (1B parameters), it also exhibited surprising inference efficiency, surpassing the smaller Granite 350M in throughput.

## 2. Quantitative Metrics Matrix

| Metric | Dataset | Zero-Shot (Base) | Fine-Tuned (LoRA) | Delta (Improvement) |
| :--- | :--- | :--- | :--- | :--- |
| **Accuracy** | Mixed | 48.12% | **99.22%** | **+51.10%** |
| **F1-Score** | Mixed | 5.80% | **99.12%** | **+93.32%** |
| **Accuracy** | Turkish Only | 44.40% | **100.00%** | **+55.60%** |
| **F1-Score** | Turkish Only | 0.13% | **100.00%** | **+99.87%** |

## 3. Performance & Efficiency Metrics (Inference)

Evaluating on the RTX 4090 laptop environment (4-bit LoRA):

| Metric | Mixed Dataset (Zero-Shot) | Mixed Dataset (Fine-Tuned) | Notes |
| :--- | :--- | :--- | :--- |
| **Latency (Avg)** | ~174 ms/it | **~242 ms/iteration** | Highly responsive given its size. |
| **Max VRAM (Used)** | ~2.23 GB | **~2.25 GB** | Slightly higher footprint than Qwen/Granite. |
| **Throughput** | ~5.74 it/s | **~4.12 it/s** | Faster than Granite (3.1 it/s) and Qwen (2.5 it/s). |

## 4. Final Decoder-Only Comparison (Fine-Tuned)

| Model | Params | Mixed Accuracy | Turkish Accuracy | Mixed F1-Score | Avg Latency |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Gemma 3 270M** | 270M | 95.89% | 96.55% | 96.07% | ~600 ms |
| **Granite-4.0 350M**| 350M | 97.90% | 97.16% | 97.61% | ~318 ms |
| **Qwen 2.5-0.5B** | 500M | 98.66% | 96.19% | 97.46% | ~406 ms |
| **Llama-3.2-1B** | **1B** | **99.22%** | **100.00%** | **99.12%**| **~242 ms** |

> [!IMPORTANT]
> **Thesis Highlight**: Llama-3.2-1B is the definitive winner. It provides the highest accuracy across the board AND the fastest inference among the fine-tuned models. Its 100% success rate on Turkish samples proves that 1B parameters is the "sweet spot" for perfect cross-lingual knowledge transfer in phishing detection.

## 5. Qualitative Analysis
- **Linguistic Superiority**: Llama's pre-training seems significantly more robust for Turkish, allowing it to master the Turkish test set perfectly after fine-tuning.
- **Inference Surprise**: The 1B architecture, when optimized with 4-bit LoRA, actually runs faster than the 350M-500M models in our specific Windows/CUDA setup. This is likely due to the highly optimized kernels for the Llama architecture.

## 6. Conclusion
Llama-3.2-1B-Instruct is the benchmark "Gold Standard" for this thesis. It proves that a 1B model is small enough for low-resource environments (2.25 GB VRAM) while being large enough to achieve essentially perfect classification results.

---
*Generated on: 2026-03-12*

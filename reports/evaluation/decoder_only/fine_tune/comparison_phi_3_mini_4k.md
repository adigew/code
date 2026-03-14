# Phi-3-mini-4k-instruct: Zero-Shot vs. Fine-Tuning Comparison

This document summarizes the performance of the `microsoft/Phi-3-mini-4k-instruct` (3.8B) model on the phishing classification task, comparing its baseline (zero-shot) performance against its fine-tuned (LoRA) state. Both evaluations were run using 4-bit `nf4` quantization and a standardized sequence length of 768 tokens to ensure fair comparison.

## 1. Mixed Dataset Performance (Turkish + English)

| Metric | Zero-Shot (Baseline) | Fine-Tuned (LoRA) | Change |
| :--- | :--- | :--- | :--- |
| **Accuracy** | 0.5425 | **0.9842** |  +0.4417 (▲ 81%) |
| **F1 Score** | 0.6888 | **0.9836** |  +0.2948 (▲ 42%) |
| **Format Errors**| 6,871 (39.6%) | **4,416 (25.4%)** |  -2,455 (▼ 35%) |
| **Latency** | ~101 mins | *~118 mins* | Slightly Slower |
| **VRAM Usage**| 2.53 GB | 2.92 GB | +0.39 GB (LoRA Overhead) |

**Analysis (Mixed):**
The fine-tuning process resulted in a **massive improvement in predictive accuracy**, jumping from a near-random ~54% to an exceptional 98.4%. The model successfully learned the distinction between phishing and legitimate emails across both languages. However, we observe that the format errors (hallucinations outside the "0" or "1" instruction) only dropped from ~39% to ~25%. This indicates that while the model knows the right answer, it still struggles to suppress elaborations on highly complex, mixed-language outlier emails.

---

## 2. Turkish Dataset Performance

| Metric | Zero-Shot (Baseline) | Fine-Tuned (LoRA) | Change |
| :--- | :--- | :--- | :--- |
| **Accuracy** | 0.5509 | **0.9754** |  +0.4245 (▲ 77%) |
| **F1 Score** | 0.7091 | **0.9773** |  +0.2682 (▲ 37%) |
| **Format Errors**| 23 (0.8%) | **12 (0.4%)** |  -11 (▼ 47%) |
| **Latency** | ~15 mins | *~17 mins* | Slightly Slower |
| **VRAM Usage**| 2.53 GB | 2.92 GB | +0.39 GB (LoRA Overhead) |

**Analysis (Turkish):**
The Turkish dataset showcases the ideal scenario for this model. Format errors were already practically non-existent in the baseline (<1%), and fine-tuning halved them further. The accuracy on purely Turkish phishing/legitimate emails improved dramatically to **97.5%**, with an F1 score of **0.977**. This proves that Phi-3-mini is highly capable of understanding Turkish nuance and strictly following instructions when the input data is relatively clean and within standard token limits.

---

## Conclusion & Thesis Implications

1. **Efficacy of LoRA Fine-Tuning**: The data clearly demonstrates the necessity and effectiveness of fine-tuning for this specific task. Baseline models fail to provide reliable binary classifications, whereas fine-tuned models reach production-level reliability (>97% accuracy).
2. **The "Format Error" Phenomenon**: Phi-3 exhibits an interesting behavior on the Mixed dataset. Despite high accuracy on *valid* predictions, it refuses to answer strictly with '0' or '1' on roughly a quarter of the mixed dataset. This contrasts with Llama 3.2 and Qwen 2.5, which generally adapt better to strict formatting instructions post-fine-tuning. This could be highlighted in the thesis as an architectural or alignment quirk of the Phi-3 series when dealing with multi-lingual, noisy data.
3. **Hardware Efficiency**: Retaining a VRAM footprint of under 3GB makes Phi-3 an excellent candidate for local, edge-device deployment for phishing detection.

# Gemma-3-1B-it: Zero-Shot vs. Fine-Tuning Comparison

This document summarizes the performance of the `google/gemma-3-1b-it` (1B) model on the phishing classification task, comparing its baseline (zero-shot) performance against its fine-tuned (LoRA) state. Both evaluations were run using 4-bit `nf4` quantization and a standardized sequence length of 768 tokens to ensure fair comparison.

## 1. Mixed Dataset Performance (Turkish + English)

| Metric | Zero-Shot (Baseline) | Fine-Tuned (LoRA) | Change |
| :--- | :--- | :--- | :--- |
| **Accuracy** | 0.4863 | **0.9863** |  +0.5000 (▲ 103%) |
| **F1 Score** | 0.6506 | **0.9858** |  +0.3352 (▲ 51%) |
| **Format Errors**| 3,852 (22.2%) | **4,059 (23.4%)** |  +207 (▲ ~1%) |
| **Latency** | ~74 mins | *~139 mins* | Slower Inference |
| **VRAM Usage**| 1.84 GB | 1.83 GB | Negligible change |

**Analysis (Mixed):**
The fine-tuning process resulted in a **phenomenal improvement in predictive accuracy**, jumping from a completely random guessing state (~48%) to an exceptional 98.6%. The model successfully learned the distinction between phishing and legitimate emails across both languages. 
Interestingly, the format errors (hallucinations outside the "0" or "1" instruction) did *not* decrease; they slightly increased to ~23%. This indicates that while the model knows the right answer perfectly well, it resists the strict binary output constraint on complex, mixed-language emails, preferring to generate explanatory text alongside the prediction.

---

## 2. Turkish Dataset Performance

| Metric | Zero-Shot (Baseline) | Fine-Tuned (LoRA) | Change |
| :--- | :--- | :--- | :--- |
| **Accuracy** | 0.5456 | **0.9870** |  +0.4414 (▲ 81%) |
| **F1 Score** | 0.7060 | **0.9880** |  +0.2820 (▲ 40%) |
| **Format Errors**| 6 (0.2%) | **17 (0.6%)** |  +11 (Slight Increase) |
| **Latency** | ~11 mins | *~21 mins* | Slower Inference |
| **VRAM Usage**| 1.84 GB | 1.83 GB | Negligible change |

**Analysis (Turkish):**
On the purely Turkish dataset, the fine-tuned Gemma-3-1B achieved near-perfect scores (98.7% Accuracy, 0.988 F1). Format errors remained virtually non-existent (<1%). This proves that when the input language is consistent and the sequence is within limits, Gemma-3-1B is highly capable of understanding Turkish nuance and strictly following formatting instructions. The memory footprint of strictly < 2GB makes this an incredibly powerful option for low-resource deployment.

---

## Conclusion & Thesis Implications

1. **Size vs. Performance Effectiveness**: At only 1 Billion parameters and ~1.8GB of VRAM usage, this model hits ~98.6% accuracy after fine-tuning. This is a monumental finding for the thesis, proving that extremely small, modern architectures (Gemma 3) can rival models 3-8x their size (like Phi-3 3.8B or larger variations) when strictly fine-tuned for a binary classification task.
2. **The "Explanation Bias"**: Similar to Phi-3-mini, Gemma-3-1B exhibits a strong "Explanation Bias" in the noisy, mixed-language dataset. Even after fine-tuning strictly on a "Provide ONLY 1 or 0" prompt, it still generates conversational or explanatory text ~23% of the time, leading to format extraction errors during evaluation (if not parsed generously). This highlights a trait of newer instruct models: they are intensely aligned to be helpful and chatty, which actively fights against strict formatting constraints.
3. **Inference Speed Shift**: Noticeably, the fine-tuned model took almost twice as long to evaluate as the zero-shot base model on both datasets. This is likely tied to the format errors; when the model ignores the "stop at 1 token" rule and starts generating explanations, it drastically increases total generation time.

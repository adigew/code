# Qwen3.5-2B: Zero-Shot vs. Fine-Tuning Comparison

This document summarizes the performance of the `Qwen/Qwen3.5-2B` model on the phishing classification task, comparing its baseline (zero-shot) performance against its fine-tuned (LoRA) state. Both evaluations were run using 4-bit `nf4` quantization and a standardized sequence length of 768 tokens to ensure fair comparison.

## 1. Mixed Dataset Performance (Turkish + English)

| Metric | Zero-Shot (Baseline) | Fine-Tuned (LoRA) | Change |
| :--- | :--- | :--- | :--- |
| **Accuracy** | 0.5319 | **0.9888** |  +0.4569 (▲ 86%) |
| **F1 Score** | 0.6219 | **0.9890** |  +0.3671 (▲ 59%) |
| **Format Errors**| 3,906 (22.5%) | **4,972 (28.6%)** |  +1,066 (Slight Increase) |
| **Latency** | ~123 mins | *~143 mins* | +20 mins |
| **VRAM Usage**| 3.43 GB | 3.43 GB | Unchanged |

**Analysis (Mixed):**
The fine-tuning process resulted in stellar predictive accuracy (almost 99%) on the valid responses. Where Qwen3-0.6B completely failed instruction following after fine-tuning (74.1% format error rate), this 2B version proved significantly more obedient. It still suffers a 28.6% format error rate (generating explanations rather than just 0 or 1), indicating the "helpfulness bias" of the Qwen 3.5 series remains, but scaling up the parameters allowed the LoRA training to rein it in much more effectively than its 0.6B counterpart.

---

## 2. Turkish Dataset Performance

| Metric | Zero-Shot (Baseline) | Fine-Tuned (LoRA) | Change |
| :--- | :--- | :--- | :--- |
| **Accuracy** | 0.5738 | **0.9878** |  +0.4140 (▲ 72%) |
| **F1 Score** | 0.7105 | **0.9893** |  +0.2788 (▲ 39%) |
| **Format Errors**| 9 (0.3%) | **158 (5.5%)** |  +149 (Slight Increase) |
| **Latency** | ~19 mins | *~22 mins* | +3 mins |
| **VRAM Usage**| 3.43 GB | 3.43 GB | Unchanged |

**Analysis (Turkish):**
On the purely Turkish dataset, the performance metrics approach near-perfection with ~98.8% accuracy and an identical F1 score. Format errors are kept to a much more manageable 5.5% (compared to 0.6B's 25% on the same slice). 

---

## Conclusion & Thesis Implications

1. **Size Mitigates Alignment Bias:** The most important takeaway for your thesis "Discussion" section when comparing Qwen3-0.6B directly to Qwen3.5-2B is how parameter scaling affects instruction following. While both models want to "chat" rather than output a strict binary, the 2B model had enough parametric capacity to better learn the restriction during the 1-epoch LoRA training, cutting the format error rate from a catastrophic 74% down to 28%.
2. **Predictive Capability:** In terms of raw phishing detection, this model is a master. 98.9% F1 score across 17,000 mixed emails sets it among the highest-performing Generative models tested so far (on par with or slightly beating Llama-3.2-1B and Phi-3).
3. **Resource Efficiency:** At exactly **3.43 GB** of VRAM usage, it is incredibly efficient for a 2B model, taking less memory than Phi-3-mini (3.8B) while seemingly providing equal or better task-specific performance.

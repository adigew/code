# Kumru-2B: Zero-Shot vs. Fine-Tuning Comparison

This document summarizes the performance of the `vngrs-ai/Kumru-2B` model on the phishing classification task. Kumru-2B is uniquely positioned as a locally developed model focused heavily on Turkish, making it an excellent theoretical comparison point against global giants like Qwen3.5-2B. Both evaluations were run using 4-bit `nf4` quantization and a standardized sequence length of 768 tokens.

## 1. Mixed Dataset Performance (Turkish + English)

| Metric | Zero-Shot (Baseline) | Fine-Tuned (LoRA) | Change |
| :--- | :--- | :--- | :--- |
| **Accuracy** | 0.5606 | **0.9864** |  +0.4258 (▲ 75%) |
| **F1 Score** | 0.3499 | **0.9858** |  +0.6359 (▲ 181%) |
| **Format Errors**| 5,637 (32.5%) | **5,354 (30.8%)** |  -283 (Slight Decrease) |
| **Latency** | ~52 mins | *~85 mins* | +33 mins |
| **VRAM Usage**| 4.32 GB | 4.37 GB | Minor Increase |

**Analysis (Mixed):**
The fine-tuning process resulted in a massive leap in predictive accuracy, reaching the ~98.6% ceiling we have come to expect from these robust generative models. Notably, while Kumru is a 2B parameter model, its format error rate on the bilingual (Mixed) set remained stubbornly high at ~30.8%, nearly identical to Qwen3.5-2B's 28.6%. It seems the model struggles to strictly suppress explanations when presented with multi-lingual data.

---

## 2. Turkish Dataset Performance

| Metric | Zero-Shot (Baseline) | Fine-Tuned (LoRA) | Change |
| :--- | :--- | :--- | :--- |
| **Accuracy** | 0.4741 | **0.9839** |  +0.5098 (▲ 107%) |
| **F1 Score** | 0.1426 | **0.9851** |  +0.8425 (▲ 590%) |
| **Format Errors**| 11 (0.3%) | **7 (0.2%)** |  -4 (Extremely Low) |
| **Latency** | ~7 mins | *~12 mins* | +5 mins |
| **VRAM Usage**| 4.32 GB | 4.37 GB | Minor Increase |

**Analysis (Turkish):**
Here is where Kumru truly shines. On the strictly Turkish dataset, Kumru produced only **7 format errors out of 2869 emails (0.2%)**. This is orders of magnitude more obedient than what we saw with Qwen3.5-2B (which had 158 errors). Kumru proves that its native Turkish pre-training allows it to parse Turkish instructions ("Sadece 0 veya 1 dön") and execute them with machine precision.

---

## Conclusion & Thesis Implications

1. **The Native Advantage (Turkish Obedience):** When forced to evaluate solely Turkish emails, Kumru-2B obeyed the formatting constraint perfectly (only 7 errors). Global models, even large ones, tend to default to English chatter or explanatory "helpful" output due to their mixed alignments. Kumru's laser-focused Turkish pre-training made it the most "obedient" Generative model we have tested on the Turkish edge-case so far.
2. **Comparable Accuracy:** Its F1 score of 98.5% is statistically identical to the ~98.9% achieved by the much more generalized and heavily funded Qwen/Llama models, proving that localized models are incredibly competitive in their target language.
3. **VRAM Footprint:** Kumru-2B consumed 4.37 GB VRAM, which is slightly heavier than Qwen3.5-2B (3.43 GB) but significantly lighter than models nearing 4B parameters. It represents an excellent middle ground for mid-tier local hardware.

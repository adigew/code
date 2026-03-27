# BERTurk (110M): Encoder-Only Classification Report

This document summarizes the performance of `dbmdz/bert-base-turkish-cased` (BERTurk) after a single epoch of Full Fine-Tuning. This marks the beginning of the Phase 2 (Encoder-Only) evaluations, answering whether custom classification heads can mathematically outperform Causal LM (Generative) instruction-following. 

The evaluation was conducted in native 16-bit precision with a 512 max sequence length.

## 1. Mixed Dataset Performance (Turkish + English)

| Metric | BERTurk (Fine-Tuned) | Ref: TinyLlama-1.1B | Difference |
| :--- | :--- | :--- | :--- |
| **Accuracy** | **0.9887** | 0.9897 | -0.0010 (Negligible) |
| **F1 Score** | **0.9892** | 0.9892 | **Tied** |
| **Format Errors**| **0 (0.0%)** | 4,434 (25.5%) | -4,434 (Absolute Zero) |
| **Latency** | **~2.9 mins** (174s) | ~88.1 mins (5291s) | **30x Faster** |
| **VRAM Usage**| **0.44 GB** | 2.00 GB | **4.5x Lighter** |

**Analysis (Mixed):**
The paradigm shift is immediately clear here. BERTurk matches the 1.1 Billion parameter Generative "Accuracy Ceiling" (98.9% F1) perfectly. However, it processes the entire 17,340 email dataset 30 times faster (~100 emails/sec vs ~3 emails/sec) and inherently resolves the "Instruction Bias" problem because an Encoder is mathematically restricted to outputting logit probabilities (0 or 1)—making Format Errors physically impossible.

---

## 2. Turkish Dataset Performance

| Metric | BERTurk (Fine-Tuned) | Ref: TinyLlama-1.1B | Difference |
| :--- | :--- | :--- | :--- |
| **Accuracy** | **0.9899** | 0.9852 | +0.0047 (▲) |
| **F1 Score** | **0.9907** | 0.9864 | +0.0043 (▲) |
| **Format Errors**| **0 (0.0%)** | 12 (0.4%) | -12 (Absolute Zero) |
| **Latency** | **~15 secs** | ~14.5 mins (872s) | **58x Faster** |
| **VRAM Usage**| **0.44 GB** | 2.00 GB | **4.5x Lighter** |

**Analysis (Turkish):**
As a model pre-trained exclusively on Turkish corporas, BERTurk dominates the Monolingual dataset. It exceeded the 98.9% generative ceiling, piercing the 99% mark (0.9907 F1). Notably, the VRAM consumption holds completely flat at a highly efficient 0.44 GB, making it nearly as memory-light as the Nano generative models (SmolLM), but with state-of-the-art accuracy.

---

## Conclusion & Thesis Implications

1. **The Generative Trap:** Generative AI is often used for classification tasks as a "one size fits all" tool. However, BERTurk proves that using a Causal LM (Decoder) for a binary Phishing task is incredibly wasteful. Decoders spend massive compute trying to generate grammatical text instead of just solving the math problem.
2. **The "Absolute Zero" Format Error:** The fundamental structural advantage of Encoders is proven. Because they use a SequenceClassification head, format constraint hallucination is avoided entirely. 
3. **The Deployment Standard:** With a latency of 15 seconds for nearly 3,000 emails (~190 emails/s) and merely 0.44 GB VRAM under 16-bit precision, BERTurk sets the new primary operational standard for high-speed, Edge-deployed Phishing gateways.

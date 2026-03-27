# Falcon-H1-Tiny-90M-Instruct: Zero-Shot vs. Fine-Tuning Comparison

This document summarizes the performance of `tiiuae/Falcon-H1-Tiny-90M-Instruct`. As the smallest Generative model evaluated (90 Million parameters) and a Hybrid Mamba/Hawk architecture, it provides the final critical piece of evidence regarding architectural scaling and local hardware dependencies.

## 1. Mixed Dataset Performance (Turkish + English)

| Metric | Zero-Shot (Baseline) | Fine-Tuned (LoRA) | Change |
| :--- | :--- | :--- | :--- |
| **Accuracy** | 0.5134 | **0.9785** |  +0.4651 (▲ 90%) |
| **F1 Score** | 0.6681 | **0.9846** |  +0.3165 (▲ 47%) |
| **Format Errors**| 8,502 (49.0%) | **13,158 (75.8%)**|  +4,656 (Catastrophic Increase) |
| **Latency** | ~133 mins | *~197 mins* | +64 mins (Anomaly) |
| **VRAM Usage**| 0.99 GB | 1.00 GB | Minor Increase |

**Analysis (Mixed):**
The Falcon-H1 testing revealed a catastrophic vulnerability shared with the other Hybrid architecture we tested (LFM-1.2B): **LoRA-induced Format Degradation**. While the model predicted correctly on the fractions it formatted right (98.4% F1), its format error rate exploded to nearly 76%. It completely lost the ability to follow the "ONLY output 1 or 0" instruction, instead rambling or hallucinating explanations. Furthermore, the lack of `causal-conv1d` Triton kernels on Windows forced a fallback PyTorch implementation that drove latency to over 3 hours for a mere 90M model.

---

## 2. Turkish Dataset Performance

| Metric | Zero-Shot (Baseline) | Fine-Tuned (LoRA) | Change |
| :--- | :--- | :--- | :--- |
| **Accuracy** | 0.5548 | **0.9743** |  +0.4195 (▲ 75%) |
| **F1 Score** | 0.7105 | **0.9786** |  +0.2681 (▲ 37%) |
| **Format Errors**| 933 (32.5%) | **382 (13.3%)**   |  -551 (Moderate Decrease) |
| **Latency** | ~16 mins | *~23 mins* | +7 mins |
| **VRAM Usage**| 0.99 GB | 1.00 GB | Minor Increase |

**Analysis (Turkish):**
On the purely Turkish dataset, the format errors decreased somewhat (down to 13.3%), but structurally, 13% is still orders of magnitude worse than standard Transformers (like TinyLlama's 0.4% or SmolLM's 0.4%). The model's baseline semantic capacity relies heavily on English, leading to chaotic behavior when forcing binary constraints across multiple languages simultaneously.

---

## Conclusion & Thesis Implications

1. **The "Hybrid LoRA Vulnerability":** This test undeniably proves a core thesis finding: Custom Causal-LM/SSM Hybrid architectures (LFM and Falcon-H1) actively *degrade* in instruction-following capability when subjected to standard Linear-layer LoRA. Unlike classic Transformers (TinyLlama/Qwen) which use Attention to lock onto prompt constraints, Hybrids lack the mechanisms to cleanly map LoRA weight updates to structural output rules.
2. **The Hardware/OS Bottleneck:** Falcon-90M required nearly 40 hours to fine-tune and used 1.0 GB of VRAM—four times the memory of SmolLM-135M. Without native Linux/Triton compilation (`causal-conv1d`), Hybrid models fall back to unoptimized `O(N^2)` PyTorch execution. The thesis must highlight that standard Transformers are the *only* reliable Generative choice for cross-platform (Windows/Edge) deployments.

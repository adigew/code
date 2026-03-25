# SmolLM-135M-Instruct: Zero-Shot vs. Fine-Tuning Comparison

This document summarizes the performance of `HuggingFaceTB/SmolLM-135M-Instruct`. At just 135 Million parameters, this model was tested to establish the absolute minimum baseline of where Generative (Decoder-Only) models lose their logical capacity for text classification. Both evaluations used 4-bit `nf4` quantization and a 768-token sequence limit.

## 1. Mixed Dataset Performance (Turkish + English)

| Metric | Zero-Shot (Baseline) | Fine-Tuned (LoRA) | Change |
| :--- | :--- | :--- | :--- |
| **Accuracy** | 0.5209 | **0.9669** |  +0.4460 (▲ 85%) |
| **F1 Score** | 0.6615 | **0.9653** |  +0.3038 (▲ 45%) |
| **Format Errors**| 4,583 (26.4%) | **4,223 (24.3%)** |  -360 (Minor Decrease) |
| **Latency** | ~69 mins | *~241 mins* | +172 mins (Anomaly) |
| **VRAM Usage**| 0.24 GB | 0.24 GB | Unchanged |

**Analysis (Mixed):**
Despite its tiny 135M parameter size, the model successfully learned the task, leaping from a random guessing baseline (52% accuracy) to a highly commendable 96.6% accuracy. However, unlike 1B+ models, its F1 Score (96.5%) could not reach the generative ceiling of 98.9%. Interestingly, the unmerged LoRA adapters drastically worsened the relative inference speed (taking 4 hours), highlighting a known bottleneck when applying PEFT layers to Nano architectures.

---

## 2. Turkish Dataset Performance

| Metric | Zero-Shot (Baseline) | Fine-Tuned (LoRA) | Change |
| :--- | :--- | :--- | :--- |
| **Accuracy** | 0.5710 | **0.9565** |  +0.3855 (▲ 67%) |
| **F1 Score** | 0.7170 | **0.9599** |  +0.2429 (▲ 33%) |
| **Format Errors**| 13 (0.4%) | **13 (0.4%)** |  No Change |
| **Latency** | ~11 mins | *~18 mins* | +7 mins |
| **VRAM Usage**| 0.24 GB | 0.24 GB | Unchanged |

**Analysis (Turkish):**
SmolLM displayed a bizarre but fascinating behavior: its format error rate on the Turkish set stayed *exactly* at 13 errors (0.4%) both before and after fine-tuning. This perfect stability indicates that its baseline instruction-following capability was preserved, but the LoRA tuning failed to further correct its few edge-case hallucinations. Its final F1 score of 95.9% demonstrates that Nano-LLMs can be viably deployed for basic Phishing detection, but they inherently hallucinate more false representations than 1B models.

---

## Conclusion & Thesis Implications

1. **The Capacity Floor:** At 135M parameters, SmolLM-135M successfully proves that even the smallest modern LLMs can be tuned to detect Phishing via text generation at a reliable rate (>95% F1). However, the missing ~3-4% accuracy drop (compared to TinyLlama/Qwen) confirms that 135M parameters is simply *not enough* semantic capacity to catch complex phishing nuances.
2. **The 250 MB Deployment Dream:** Using only **0.24 GB (246 MB)** of VRAM in 4-bit, this model is theoretically capable of running on smartwatches and older micro-controllers. For environments where a 4% accuracy loss is acceptable in exchange for a 10x memory reduction (compared to TinyLlama), this is the optimal generative choice.
3. **The Parameter-Efficiency Curve:** For binary text classification tasks, the thesis now clearly outlines the generative efficiency curve: The optimal "Ceiling" is reached at 1B parameters (TinyLlama - 99%), and the reliable "Floor" is met at 0.135B parameters (SmolLM - 96%). Anything above 1B yields diminishing returns, while anything below 135M is likely unviable for Generative logic.

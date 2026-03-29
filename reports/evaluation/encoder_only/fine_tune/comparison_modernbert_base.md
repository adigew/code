# ModernBERT-Base (149M): Next-Gen Encoder Report

This document analyzes the performance of `answerdotai/ModernBERT-base`, a cutting-edge 2024 architecture featuring Rotary Positional Embeddings (RoPE), Unpadding, and highly compressed parameters (149M). It was tested to determine if sheer architectural modernization can outperform the massive scale of older Multilingual SOTA models like XLM-RoBERTa (278M).

The model was trained under our strict 1 Epoch, 32 Effective Batch Size limitation using stable FP32 precision sequences (512 max length).

## 1. Mixed Dataset Performance (Turkish + English)

| Metric | ModernBERT-Base | Record: XLM-RoBERTa | Difference |
| :--- | :--- | :--- | :--- |
| **Accuracy** | **0.9926** | 0.9916 | +0.0010 (▲) |
| **F1 Score** | **0.9930 (New Record)**| 0.9920 | +0.0010 (▲) |
| **Format Errors**| **0 (0.0%)** | 0 (0.0%) | None |
| **Latency** | **~5.1 mins** (305s) | ~2.9 mins (177s) | Slower Inference |
| **VRAM Usage**| **0.58 GB** | 1.06 GB | **45% Lighter** |

**Analysis (Mixed):**
The thesis has crowned a new absolute champion. Despite not being a dedicated multilingual model and possessing 129 Million fewer parameters than XLM-RoBERTa, ModernBERT's advanced structural features (RoPE and dense pre-training) allowed it to generalize perfectly across the Mixed (English+Turkish) phishing dataset, scoring a historic **0.9930 F1**. Furthermore, it achieved this while using barely 0.58 GB of VRAM.

---

## 2. Turkish Dataset Performance

| Metric | ModernBERT-Base | Reference: DistilBERTurk | Difference vs Native Turkish |
| :--- | :--- | :--- | :--- |
| **Accuracy** | **0.9836** | 0.9843 | -0.0007 (▼) |
| **F1 Score** | **0.9848** | 0.9854 | -0.0006 (▼) |
| **Format Errors**| **0 (0.0%)** | 0 (0.0%) | Absolute Zero |
| **Latency** | **~45 secs** | ~9 secs | Slower Inference |
| **VRAM Usage**| **0.58 GB** | 0.28 GB | Slightly Heavier |

**Analysis (Turkish):**
On the purely Turkish dataset, ModernBERT proves it can nearly match Native Turkish models (scoring 0.9848 vs DistilBERTurk's 0.9854). The only observed edge-case with ModernBERT is its native PyTorch latency; without optimized FlashAttention-2 Triton backends, its complex attention mechanism processes text slower than classic BERT architectures (~60 emails/sec vs ~300 emails/sec).

---

## Conclusion & Next-Gen Thesis Implications

1. **Architecture Beats Scale:** ModernBERT proves that a highly optimized 149M architecture from 2024 can defeat a massive 278M architecture from 2020 (XLM-R) in semantic classification, even when crossing language barriers it wasn't natively designed for.
2. **The "Gateway" Gold Standard:** For a modern enterprise "Phishing Gateway", ModernBERT offers the highest mathematical detection matrix (99.30%) while barely scratching Edge device memory (0.58 GB VRAM).
3. **The Final Frontier (ModernBERT-Large):** With the Base model shattering the thesis record, the only remaining academic curiosity is evaluating the 395M parameter **ModernBERT-Large**.

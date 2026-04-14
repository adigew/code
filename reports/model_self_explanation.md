# Model Self-Explanation and Qualitative Findings

This report summarizes the interpretability findings (XAI) for the Turkish Phishing Detection thesis, focusing on the specialized "Vesta" synthetic dataset and real-world adversarial samples.

## 1. Dual-Layer Interpretability Framework
We have identified that a binary classification (0/1) is insufficient for SOC trust. Our framework utilizes:
- **Intuition Layer (Encoder):** Bidirectional self-attention heatmaps (mmBERT) to show high-information density clusters.
- **Reasoning Layer (Decoder):** Natural language causal rationales (Llama-3.2) via Chain-of-Thought (CoT).

## 2. Core Findings (Tespitlerimiz)

### A. Link Sensitivity Bias (Bağlantı Hassasiyeti Yanlılığı)
- **Observation:** Models with 100% F1-score on paper still flag legitimate emails as phishing if they contain structural links (e.g., bank-confirmation links).
- **Cause:** The fine-tuning process strongly correlates the presence of a "link" with "phishing" intent, sometimes bypassing the context of the sender.
- **Academic Value:** This documents the "Adversarial Vulnerability" of lightweight models.

### B. Helpful AI Bias (Cevaplama Yanlılığı)
- **Observation:** Decoder models (base) frequently fail to output a simple "0" or "1", instead explaining why the email is phishing.
- **Solution:** Instruction fine-tuning (LoRA) is mandatory to collapse the model's weights into a deterministic classification head.

### C. Authority and Urgency Duality
- **Observation:** Encoders (mmBERT) are better at ignoring the "authoritative tone" and focusing on the "transactional intent".
- **Evidence:** While Llama-3.2 sometimes gets deceived by very polite but malicious Turkish, mmBERT correctly flags the anomalous link.

## 3. Top-5 Curated Case Studies
Refer to `scripts/generate_final_thesis_plots.py` for the code and `figures/thesis/` for the images mapping these findings:

1. **Safe Academic Case:** High focus on "Sayın Prof. Dr." (Visual) + "Professional tone" (Reasoning).
2. **Safe Corporate Case:** "Transaction confirmation" (Valid rationale).
3. **Phishing Security Case:** "Fake urgency" + "Random URL" (Detected by both layers).
4. **Phishing Authority Case:** "Authority impersonation" (Caught by mmBERT's bidirectional check).
5. **Bias Case (False Positive):** Proves the "Link Sensitivity Bias" for the thesis discussion.

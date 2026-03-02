# Optional Error Analysis & Explainability (XAI) Reminder

This document serves as a reminder for the **optional** Error Analysis phase of the thesis, specifically focusing on evaluating model reasoning without impacting the core performance metrics or hardware resources (RAM/VRAM).

## 🎯 Goal
To provide explainability (why a model classified an email as phishing) for **specific, interesting cases** (e.g., False Positives in Turkish) without slowing down the main inference pipeline or requiring complex attention-map tracking during primary evaluation.

## 🛠️ Proposed Workflow (Post-Evaluation)

1.  **Main Evaluation:** 
    - Train and evaluate all models (`encoder_only`, `decoder_only`, `mix_models`) strictly for classification (`0` or `1`).
    - Collect core metrics: Accuracy, Precision, Recall, F1-Score, and execution time.
2.  **Identify Edge Cases:**
    - Filter the test results to find **False Positives** (Legitimate emails marked as Phishing) and **False Negatives** (Phishing emails missed by the model).
    - Select a small subset (e.g., 50-100 emails) of these errors, particularly focusing on the Turkish test set.
3.  **Explainability Analysis (Offline):**
    - Load the *already fine-tuned* decoder-only model (e.g., Qwen, Gemma).
    - Run these specific edge cases through the model with a **Zero-Shot Prompt** asking for reasoning.
    - *Example Prompt:* 
      ```
      You are an expert cybersecurity analyst. You previously classified the following Turkish email as Phishing. Explain your reasoning step-by-step. Focus on urgency, suspicious links, and sender domains.
      
      Email: {email_text}
      ```
4.  *(Alternative/Addition)* **Feature Attribution (Captum/SHAP):**
    - For encoder-only models (or if you want mathematical word-level weights instead of text generation), use a library like `Captum`.
    - Feed the edge cases into the model and extract the feature importance scores to highlight which exact Turkish words triggered the "Phishing" decision.

## ⚠️ Key Considerations for Thesis Writing
- Emphasize that this XAI module is **decoupled** from the main pipeline to preserve the "Resource-Efficiency" aspect of the thesis.
- This analysis adds significant depth to the discussion chapter, showing that you not only measured performance but also investigated *why* models fail in low-resource languages.

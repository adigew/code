# Recommended Lightweight Models for Phishing Detection (<0.6B Parameters)

Based on the requirements of your thesis focusing on Turkish phishing email detection using Small Language Models (SLMs) under 0.6 billion parameters, here is a curated list of the best state-of-the-art models suited for your comparative analysis.

## 1. Encoder-Only Architectures
These models are optimized for rapid classification and feature extraction, making them highly efficient for sequence classification tasks like phishing detection.

*   **mmBERT (Multilingual ModernBERT)**: A massively multilingual encoder built on the ModernBERT architecture, trained on over 1,800 languages. It brings ModernBERT's memory efficiency and speed improvements to multilingual contexts, making it highly competitive for Turkish.
*   **ModernBertMultilingual**: A recent variant using the ModernBERT-base architecture trained from scratch with a modified vocabulary from the Qwen2.5 series. Though primarily focused on East Asian languages and English, it demonstrates strong multilingual capabilities.
*   **BERTurk (Base)**: The foundational Turkish BERT model (~110M parameters). While not strictly "Modern," it remains a critical baseline for any Turkish NLP task due to its domain-specific pre-training.
*   **multilingual-DistilBERT**: A lighter, faster version of mBERT (~135M parameters). It retains significant multilingual performance while drastically reducing F1-score degradation, fitting perfectly into the resource-constrained criteria.

## 2. Decoder-Only Generative Models
These models possess reasoning and explanation capabilities. Recent advances have pushed performance dramatically in the sub-0.6B parameter range.

*   **Qwen2.5-0.5B / Qwen2.5-0.5B-Instruct**: Sitting right at the 0.5 billion parameter mark, Alibaba's Qwen2.5 offers exceptional multilingual support (including Turkish) and instruction-following capabilities. It is one of the most powerful decoders in this size class.
*   **Granite-350M (IBM)**: A highly efficient 350-million parameter model designed for enterpise and focused tasks. It provides a strong balance of size and capability for classification with reasoning.
*   **Gemma 3 270M**: Google's latest extremely lightweight model. Supporting over 140 languages, its 270-million parameter footprint makes it ideal for fast, on-device reasoning and classification.
*   **SmolLM2-360M**: Designed specifically for on-device AI and highly optimized for efficiency in low-power environments.

## 3. Hybrid and Mamba-Based Architectures
These models replace or augment traditional Transformer attention with State Space Models (SSMs) to achieve linear-time sequence modeling, drastically reducing memory usage for longer inputs.

*   **Falcon-H1-Tiny Series**: A hybrid architecture combining Transformers and Mamba. The series includes a **100M multilingual variant** and a **0.6B reasoning variant**. They use "anti-curriculum training" to achieve outsized performance for their footprint.
*   **Turkish Mamba Models (`serda-dev/mamba-130m-hf-turkish` & `mamba-370m-hf-turkish`)**: Community-driven Mamba models specifically pre-trained or fine-tuned for Turkish, providing a direct plug-and-play SSM baseline for your language focus.
*   **TransMamba (0.6B)**: A recent hybrid approach transferring knowledge from Transformer models (like LLaMA) into a Mamba architecture, yielding highly efficient student models at the 0.6B scale.

## Recommendations for Thesis Experimentation
To build a robust comparative analysis as stated in your abstract, consider selecting at least one standout from each category:
1.  **Fast Classification Baseline**: `mmBERT` or `BERTurk`
2.  **Reasoning Decoder**: `Qwen2.5-0.5B-Instruct`
3.  **Experimental Efficient Architecture**: `Falcon-H1-Tiny (0.6B)` or `mamba-370m-hf-turkish`

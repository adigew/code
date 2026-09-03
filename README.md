# On-Device Multilingual Phishing Email Detection for Low-Resource Environments

This repository contains the complete open-source codebase, experimental evaluation pipelines, synthetic dataset generators, and LaTeX source files for the master's thesis:  
**"On-Device Multilingual Phishing Email Detection for Low-Resource Environments (Turkish)"**.

---

## 📂 Repository Structure

The project is structured into modular components for complete experimental reproducibility:

```
├── thesis_chapters/       # LaTeX source files for Chapters 1–5, bib, and metu.cls template
├── datasets/              # Cleaned benchmark splits (Training, Validation, Test)
│   └── final/             # Contains meajor_clean.csv (MeAJOR + OLTA-TR hybrid dataset)
├── scripts/               # Core execution scripts
│   ├── training/          # Encoder full fine-tuning & Decoder QLoRA fine-tuning scripts
│   ├── evaluation/        # Zero-shot and fine-tuned benchmark evaluation scripts
│   ├── preprocessing/     # Dataset cleaning, language filtering, and split generation
│   ├── generation/        # LLM pipeline for OLTA-TR synthetic persuasion dataset
│   └── inference/         # Real-time predictor and web dashboard logic
├── reports/               # Raw evaluation metric outputs and experiment logs
├── figures/               # High-resolution figures, attention heatmaps, and latency charts
├── models.md              # Complete tabular benchmark results across 25 language models
└── requirements.txt       # Dependencies for training, inference, and evaluation
```

> **Note on `extras/`:** Supplementary defense slides (`.pptx`), speaker notes, and administrative documents are stored locally in the `extras/` folder and excluded from public version control.

---

## 📊 Dataset: MeAJOR & OLTA-TR

The experiments use a hybrid multilingual benchmark combining historical corpora with modern synthetic spear-phishing:

* **MeAJOR Corpus:** Includes English samples from TREC 2005/2007 and Nazario Phishing Corpus alongside legacy Turkish spam/phishing text.
* **OLTA-TR Dataset:** A novel synthetic corpus of over 18,000 Turkish spear-phishing emails created using LLM generation grounded in **Dr. Robert Cialdini's Seven Principles of Persuasion** (*Authority, Urgency, Scarcity, Consistency, Liking, Social Proof, Unity*).

### Dataset Statistics
* **Total Samples:** 173,394 (138,715 Training, 17,339 Validation, 17,340 General Test)
* **Class Ratio:** 52.7% Phishing / 47.3% Legitimate
* **Languages:** Multilingual (English + 16.6% Turkish low-resource focus)

---

## 🚀 Key Experimental Findings

1. **Top Classifier:** **mmBERT-base** achieved the highest overall performance with a **99.49% Macro $F_1$-Score** on the isolated Turkish evaluation set, proving that phishing detection relies on psychological intent recognition rather than surface-level grammar.
2. **Generative Model Formatting Bias:** Decoders (e.g., Qwen, Gemma, Phi) demonstrated high reasoning quality but suffered from *helpfulness alignment bias*, frequently generating verbose explanations instead of strict binary tokens, resulting in high format failure rates in automated security APIs.
3. **Hardware Efficiency:** Small encoder models (e.g., mmBERT, ModernBERT, BERTurk) delivered sub-10ms inference latencies with under 1.5 GB peak VRAM usage, making them optimal for local on-device deployment (e.g., browser extensions and local email gateways).

Full benchmark metrics across all 25 models are detailed in [`models.md`](models.md).

---

## 🛠️ Getting Started

### 1. Environment Setup

Ensure Python 3.9+ and PyTorch with CUDA support are installed:

```bash
pip install -r requirements.txt
```

### 2. Fine-Tuning Models

* **Encoder Models (Full Fine-Tuning):**
  ```bash
  python scripts/training/encoder_only/fine_tune/finetune_mmbert_base.py
  ```

* **Decoder Models (QLoRA Fine-Tuning via Unsloth):**
  ```bash
  python scripts/training/decoder_only/fine_tune/finetune_qwen2_5_0_5b_it.py
  ```

### 3. Running Benchmark Evaluation

```bash
# Evaluate fine-tuned encoder on isolated test sets
python scripts/evaluation/encoder_only/fine_tune/evaluate_mmbert_base_finetuned.py
```

Results are automatically logged under `reports/` in structured JSON format.

---

## 📜 Citation & Reproduction

To support open science and reproducibility, all LaTeX source files for the manuscript are located in `thesis_chapters/`. 

```bibtex
@mastersthesis{bor2026phishing,
  author       = {Bor, Nesil},
  title        = {On-Device Multilingual Phishing Email Detection for Low-Resource Environments (Turkish)},
  school       = {Middle East Technical University},
  department   = {Cyber Security},
  year         = {2026},
  url          = {https://github.com/adigew/code}
}
```

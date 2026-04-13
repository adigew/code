# Turkish Phishing Email Detection (Thesis Project)

This repository contains the code and resources for the master's thesis: **"Privacy-Preserving and Robust Phishing Detection for Low-Resource Languages (Turkish)"**.

## 📂 Repository Structure

The project has been organized into a modular structure for clarity and reproducibility:

```
├── datasets/
│   ├── final/          # Contains the clean, merged dataset (meajor_clean.csv) used for training
│   └── raw/            # Archived raw data sources (Vesta, TREC, etc.) - ignored by git
│
├── scripts/
│   ├── training/       # Fine-tuning scripts for LLMs (Qwen, Gemma)
│   ├── analysis/       # Scripts for EDA, plotting, and dataset statistics
│   ├── preprocessing/  # Data cleaning and merging pipelines
│   ├── generation/     # Synthetic data generation (LLM-based)
│   └── inference/      # Prediction and web application logic
│
├── reports/            # Training logs, evaluation metrics, and text reports
├── thesis_assets/      # High-quality plots and images for the thesis document
└── models_v3/          # Saved model checkpoints (ignored by git)
```

## 🚀 Getting Started

### 1. Installation

Ensure you have Python 3.8+ and CUDA support installed.

```bash
pip install -r requirements.txt
```

### 2. Dataset

The project uses a unified, cleaned dataset located at:
`datasets/final/meajor_clean.csv`

This dataset combines:
*   **English:** TREC 2007, Nazario Phishing Corpus
*   **Turkish:** 28k+ samples (including synthetic 'Vesta' dataset)
*   **Structure:** `label`, `subject`, `body`, `sender`, `language`

### 3. Usage

#### Fine-Tuning Models
The codebase maintains independent Fine-Tuning and Evaluation scripts for **15 Decoder-Only** and **11 Encoder-Only** LLMs.

**Encoder-Only Models (Sequence Classification):**
Located in `scripts/training/encoder_only/fine_tune/`
```bash
python scripts/training/encoder_only/fine_tune/finetune_berturk_.py
```

**Decoder-Only Models (Unsloth + LoRA):**
Located in `scripts/training/decoder_only/fine_tune/`
```bash
python scripts/training/decoder_only/fine_tune/finetune_gemma_3_270m_it.py
```

#### Evaluation Framework
Evaluation scripts natively iterate and produce discrete test metrics for both `test_mixed.csv` (Multilingual) and `test_turkish.csv` (Turkish Language) datasets.

**Zero-Shot Decoder Evaluation:**
```bash
python scripts/evaluation/decoder_only/base/evaluate_gemma_3_270m_it_zeroshot.py
```

**Fine-Tuned Evaluaton:**
```bash
python scripts/evaluation/encoder_only/fine_tune/evaluate_berturk__finetuned.py
```

*Note: JSON results will automatically be saved to their corresponding nested directories within `reports/evaluation/`.*

#### Visualization & Analysis
To generate the thesis plots (Dashboard, KDE Analysis, etc.):

```bash
python scripts/analysis/generate_thesis_dashboard.py
```

The output images will be saved in `thesis_assets/` or `thesis_plots_v2/`.

#### Interactive Web App
To run the detection interface:

```bash
streamlit run scripts/inference/app.py
```

## 🏆 Experimental Results

All experimental results, exact metrics (Accuracy, F1-Score), inference latencies, VRAM utilization, and qualitative observations for each of the 26 evaluated models have been comprehensively documented and categorized in [`models.md`](models.md). Please refer to this file for the complete summary of the thesis findings.

## 📊 Dataset Statistics

*   **Total Samples:** 173,394
*   **Class Balance:** 52.7% Phishing / 47.3% Legitimate
*   **Languages:** English (78%), Turkish (16.6%)
*   **Synthetic Data:** Includes "Vesta" dataset (18k samples) generated using Cialdini's principles of persuasion.

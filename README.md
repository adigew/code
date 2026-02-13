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
To train the specialized Turkish Phishing Detection models (e.g., Gemma 3 or Qwen 2.5):

```bash
# Train Gemma 3 (Recommended)
python scripts/training/finetune_gemma3.py
```

```bash
# Train Qwen 2.5
python scripts/training/finetune_qwen.py
```

*Note: Results will be saved to `reports/pilot_results_analysis.txt`.*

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

## 📊 Dataset Statistics

*   **Total Samples:** 173,394
*   **Class Balance:** 52.7% Phishing / 47.3% Legitimate
*   **Languages:** English (78%), Turkish (16.6%)
*   **Synthetic Data:** Includes "Vesta" dataset (18k samples) generated using Cialdini's principles of persuasion.

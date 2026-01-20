# Turkish Phishing Email Detection & Synthetic Data Generation

This repository houses the code for my master's thesis on **Privacy-Preserving and Robust Phishing Detection for Low-Resource Languages (Turkish)**. It explores a hybrid approach combining fine-tuned Large Language Models (LLMs) with classical Machine Learning to detect phishing emails, specifically focusing on the Turkish language.

## Thesis Overview

**Title:** Privacy-Preserving and Robust Phishing Detection for Low-Resource Languages (Turkish) using Hybrid LLM Ensembles

**Abstract:**
This thesis addresses the gap in effective phishing detection for low-resource languages, specifically Turkish, and the rising threat of AI-generated phishing attacks. It proposes a robust, hybrid detection system that combines the speed of classical machine learning (XGBoost on URL features) with the strong semantic understanding of fine-tuned Small Language Models (SLMs) like **Qwen 2.5** and **Gemma 3**.

To overcome the challenge of data scarcity in Turkish, the research introduces a novel **Synthetic Data Generation** pipeline. This pipeline leverages **Llama-3** to create high-quality, diverse phishing emails based on **Cialdini’s principles of persuasion** (e.g., Authority, Scarcity). The final system is deployed as an interactive application with **Explainable AI (XAI)** features, ensuring both high accuracy and user trust while maintaining data privacy through efficient, local model execution (QLoRA).

## Project Highlights

*   **Synthetic Data Generation:** A robust pipeline using **Llama-3** to generate high-quality, synthetic Turkish phishing emails based on Cialdini's principles of persuasion (Authority, Scarcity, etc.).
*   **LLM Fine-Tuning:** Fine-tuning scripts for state-of-the-art open-source models:
    *   **Qwen 2.5 (3B Instruct)**
    *   **Gemma 3**
    *   **Meta Llama 3**
*   **Hybrid Ensemble Model:** A tiered prediction system that combines lightweight classical models (XGBoost on URL features) with powerful LLMs for accurate and efficient detection.
*   **Interactive Web App:** A **Streamlit** application (`app.py`) for real-time email analysis, providing phishing probability scores and XAI (Explainable AI) insights.

## Repository Structure

### 1. Data Generation & Preprocessing
*   **`generate_synthetic_data.py`**: Uses **Meta-Llama-3-8B-Instruct** to create synthetic Turkish phishing emails. It iterates through persuasion principles (e.g., "Scarcity", "Social Proof") to ensure diversity.
*   **`clean_and_merge_datasets.py`**: Handles cleaning of raw text data and merging of real (`meajor`) and synthetic datasets.
*   **`extract_url_features.py`**: Extracts engineering features from URLs (length, suspicious characters, etc.) for the classical ML model.

### 2. Model Training (Fine-Tuning)
All fine-tuning scripts incorporate **QLoRA (Quantized Low-Rank Adaptation)** for memory-efficient training on consumer hardware.
*   **`finetune_qwen.py`**: Main script for fine-tuning **Qwen/Qwen2.5-3B-Instruct**. Includes comprehensive evaluation metrics (Accuracy, Precision, Recall, F1).
*   **`finetune_gemma3.py`**: Script adapted for fine-tuning **Google's Gemma 3** models.
*   **`finetune_llama3.py`**: Script for fine-tuning **Meta Llama 3**.
*   **`train_xgboost.py`**: Trains the classical XGBoost model on extracted URL features.

### 3. Inference & Application
*   **`app.py`**: The main user interface build with **Streamlit**. Allows users to paste email text and see the classification result, decision tier, and explainability report.
*   **`predictor.py`**: Contains the `HybridPredictor` class, which orchestrates the ensemble logic (Tier 1: Fast URL check -> Tier 2: Deep LLM analysis).
*   **`xai_analyzer.py`**: Provides Explainable AI capabilities, highlighting which parts of the email contributed most to the "Phishing" verdict.

### 4. Analysis & Utilities
*   **`analyze_datasets.py`**: Exploratory Data Analysis (EDA) scripts to visualize class distributions and data characteristics.
*   **`evaluate_model.py`**: Standalone script for evaluating trained model checkpoints on test sets.

## Getting Started

### Prerequisites
*   Python 3.8+
*   PyTorch with CUDA support (recommended for LLM fine-tuning)
*   Hugging Face Token (for accessing gated models like Llama-3)

### Installation
1.  Clone the repository:
    ```bash
    git clone https://github.com/yourusername/your-repo.git
    cd code
    ```
2.  Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```

### Usage

**1. Generate Synthetic Data:**
```bash
python generate_synthetic_data.py
```

**2. Fine-tune Qwen Model:**
```bash
python finetune_qwen.py
```

**3. Run the Web App:**
```bash
streamlit run app.py
```

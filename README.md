# Phishing Email Detection with Ensemble Models

This repository explores an ensemble modeling approach for robust phishing email detection, combining fine-tuned Large Language Models (LLMs) with classical Machine Learning (ML) techniques.

## Project Goals:

1.  **Superior Content-Based Detection:** Demonstrate that fine-tuned lightweight transformer/LLMs achieve higher content-based detection success compared to classical ML solutions (e.g., TF-IDF + SVM, XGBoost on URL features).
2.  **Robustness against Adversarial Phishing:** Enhance resilience against adversarial (LLM-generated) phishing attempts by fine-tuning LLMs with LoRA (Low-Rank Adaptation) and ensembling them.
3.  **Performance Improvement with URL Features:** Show that model-level ensemble combining text-based models with an optional URL-based model significantly improves performance, especially when URL information is available, compared to using only text models.

## Approach:

The system integrates two main pipelines:

*   **Text-Based Models:** Multiple fine-tuned LLMs (e.g., DistilBERT with LoRA) analyze the email content. Their output scores are then fed into a meta-classifier (e.g., Logistic Regression or XGBoost).
*   **URL-Based Model (Optional):** An XGBoost model trained on engineered URL features (extracted by `extract_url_features.py`) provides an additional layer of classification. This model is treated as an optional module.

### Ensemble Strategy:

The project utilizes a model-level ensemble approach:
*   Scores from several text models are combined.
*   If a URL model is present, its output is also incorporated into the meta-classifier.
*   If URL information is absent, a neutral imputation strategy will be tested to maintain pipeline integrity.

**Note:** Given that URL/meta information might be sparse, the URL-model is designed as an optional module. The training process will accommodate both examples with and without URLs to ensure broad applicability.

## Repository Structure:

*   `dataset_analyzer.py`: Script for initial Exploratory Data Analysis (EDA) of the dataset.
*   `preprocess_data.py`: Handles cleaning and preprocessing of raw text data.
*   `extract_url_features.py`: Extracts and engineers features from URLs present in the dataset.
*   `train_url_model.py`: Trains a classical ML model (XGBoost) using URL features.
*   `train_llm.py`: Fine-tunes a pre-trained LLM (e.g., DistilBERT) using LoRA for text-based classification.
*   `requirements.txt`: Lists all necessary Python dependencies.

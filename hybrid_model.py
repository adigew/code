import pandas as pd
import joblib
import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification
from sklearn.preprocessing import StandardScaler
import numpy as np
import os

# --- Configuration ---
XGBOOST_MODEL_PATH = os.path.join("models", "xgboost_url_model.joblib")
LLM_MODEL_PATH = os.path.join("models", "distilbert_phishing_lora", "checkpoints")

# --- Helper Functions ---
def load_xgboost_model(path):
    """Loads the trained XGBoost model."""
    return joblib.load(path)

def load_llm_model(path):
    """Loads the fine-tuned LLM model and tokenizer."""
    model = AutoModelForSequenceClassification.from_pretrained(path, local_files_only=True)
    tokenizer = AutoTokenizer.from_pretrained(path, local_files_only=True)
    return model, tokenizer

def preprocess_url_features(url_features_df):
    """
    Applies the same preprocessing (e.g., scaling) to URL features as during training.
    For this example, we'll assume no scaling was applied or it's handled internally by XGBoost.
    If a scaler was used during training, it should be loaded here.
    """
    # Placeholder: In a real scenario, you would load the fitted StandardScaler here
    # For now, we'll just ensure the column order is correct.
    expected_cols = ['num_urls', 'avg_url_length', 'num_subdomains_max', 'has_suspicious_keyword', 'has_ip_address_in_url']
    if not all(col in url_features_df.columns for col in expected_cols):
        raise ValueError(f"Missing expected URL feature columns. Expected: {expected_cols}, Got: {url_features_df.columns.tolist()}")
    return url_features_df[expected_cols]

def get_llm_prediction(text, llm_model, llm_tokenizer, device):
    """Gets prediction probabilities from the LLM model for a given text."""
    inputs = llm_tokenizer(text, truncation=True, padding="max_length", max_length=512, return_tensors="pt")
    inputs = {k: v.to(device) for k, v in inputs.items()}

    with torch.no_grad():
        outputs = llm_model(**inputs)
        logits = outputs.logits
        probabilities = torch.softmax(logits, dim=-1)
        # Return probability of the positive class (phishing, assuming label 1)
        return probabilities[:, 1].cpu().item()

def combine_predictions(llm_proba, xgboost_proba, llm_weight=0.8, threshold=0.5):
    """
    Combines predictions from both models.
    A simple weighted average is used here.
    """
    hybrid_proba = (llm_proba * llm_weight) + (xgboost_proba * (1 - llm_weight))
    return 1 if hybrid_proba >= threshold else 0, hybrid_proba

# --- Main Hybrid Model Logic ---
def main():
    """
    Main function to demonstrate the hybrid model.
    """
    print("--- Initializing Hybrid Model ---")

    # Determine device for LLM
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Using device: {device} for LLM.")

    # Load models
    try:
        xgboost_model = load_xgboost_model(XGBOOST_MODEL_PATH)
        print(f"XGBoost model loaded from {XGBOOST_MODEL_PATH}")
    except Exception as e:
        print(f"Error loading XGBoost model: {e}")
        return

    try:
        llm_model, llm_tokenizer = load_llm_model(LLM_MODEL_PATH)
        llm_model.to(device)
        llm_model.eval()
        print(f"LLM model and tokenizer loaded from {LLM_MODEL_PATH}")
    except Exception as e:
        print(f"Error loading LLM model: {e}")
        return

    print("\nHybrid Model ready for prediction.")
    print("This script currently demonstrates loading and combines models.")
    print("For actual prediction, you would integrate data acquisition and feature extraction.")

    # --- Dummy Data for Demonstration ---
    print("\n--- Demonstrating with Dummy Data ---")
    
    # Dummy text input for LLM
    dummy_text_phishing = "Click this link now to update your banking information and avoid account suspension: http://bit.ly/malicious-site"
    dummy_text_legit = "Hello, your order #12345 has shipped. Track it here: https://www.example.com/track?id=12345"
    
    # Dummy URL features (must match the training features of XGBoost)
    # Example for phishing-like features
    dummy_url_features_phishing = pd.DataFrame([{
        'num_urls': 1,
        'avg_url_length': 60.0,
        'num_subdomains_max': 3,
        'has_suspicious_keyword': 1,
        'has_ip_address_in_url': 0
    }])
    # Example for legitimate-like features
    dummy_url_features_legit = pd.DataFrame([{
        'num_urls': 1,
        'avg_url_length': 45.0,
        'num_subdomains_max': 1,
        'has_suspicious_keyword': 0,
        'has_ip_address_in_url': 0
    }])
    
    # --- Predict for Dummy Phishing ---
    print("\nPredicting for Dummy Phishing Email:")
    
    # LLM prediction
    llm_proba_phishing = get_llm_prediction(dummy_text_phishing, llm_model, llm_tokenizer, device)
    print(f"LLM Probability (phishing): {llm_proba_phishing:.4f}")
    
    # XGBoost prediction
    processed_url_features_phishing = preprocess_url_features(dummy_url_features_phishing)
    xgboost_proba_phishing = xgboost_model.predict_proba(processed_url_features_phishing)[:, 1][0]
    print(f"XGBoost Probability (phishing): {xgboost_proba_phishing:.4f}")
    
    # Hybrid prediction
    hybrid_pred_phishing, hybrid_proba_phishing = combine_predictions(llm_proba_phishing, xgboost_proba_phishing)
    print(f"Hybrid Predicted Label: {hybrid_pred_phishing}, Hybrid Probability: {hybrid_proba_phishing:.4f}")

    # --- Predict for Dummy Legitimate ---
    print("\nPredicting for Dummy Legitimate Email:")

    # LLM prediction
    llm_proba_legit = get_llm_prediction(dummy_text_legit, llm_model, llm_tokenizer, device)
    print(f"LLM Probability (phishing): {llm_proba_legit:.4f}")

    # XGBoost prediction
    processed_url_features_legit = preprocess_url_features(dummy_url_features_legit)
    xgboost_proba_legit = xgboost_model.predict_proba(processed_url_features_legit)[:, 1][0]
    print(f"XGBoost Probability (phishing): {xgboost_proba_legit:.4f}")

    # Hybrid prediction
    hybrid_pred_legit, hybrid_proba_legit = combine_predictions(llm_proba_legit, xgboost_proba_legit)
    print(f"Hybrid Predicted Label: {hybrid_pred_legit}, Hybrid Probability: {hybrid_proba_legit:.4f}")


    print("\nHybrid model demonstration finished.")


if __name__ == "__main__":
    main()

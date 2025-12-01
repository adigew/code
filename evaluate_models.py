import pandas as pd
import joblib
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score
import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification
from peft import PeftModel # Added import
import numpy as np
import os

# --- Configuration ---
CLEANED_DATA_PATH = "meajor_cleaned.csv"
URL_FEATURES_PATH = "meajor_url_features.csv"
XGBOOST_MODEL_PATH = os.path.join("models", "xgboost_url_model.joblib")
LLM_MODEL_PATH = os.path.join("models", "distilbert_phishing_lora", "checkpoints")

RANDOM_STATE = 42 # Ensure consistency with training scripts

# --- Helper Functions ---
def evaluate_model(y_true, y_pred, y_proba=None, model_name="Model"):
    """Prints evaluation metrics for a given model."""
    accuracy = accuracy_score(y_true, y_pred)
    precision = precision_score(y_true, y_pred)
    recall = recall_score(y_true, y_pred)
    f1 = f1_score(y_true, y_pred)
    
    print(f"\n--- {model_name} Evaluation ---")
    print(f"Accuracy: {accuracy:.4f}")
    print(f"Precision: {precision:.4f}")
    print(f"Recall: {recall:.4f}")
    print(f"F1 Score: {f1:.4f}")
    if y_proba is not None:
        roc_auc = roc_auc_score(y_true, y_proba)
        print(f"ROC AUC Score: {roc_auc:.4f}")

# --- Main Evaluation Logic ---
def main():
    """
    Main function to orchestrate model evaluation.
    """
    print("--- Starting Model Evaluation ---")

    # --- XGBoost Model Evaluation ---
    print("\nLoading URL features for XGBoost evaluation...")
    try:
        url_df = pd.read_csv(URL_FEATURES_PATH)
        print("URL features loaded successfully.")
    except FileNotFoundError:
        print(f"Error: URL features file not found at {URL_FEATURES_PATH}. Please ensure it exists.")
        return
    
    X_url = url_df.drop('label', axis=1)
    y_url = url_df['label']
    
    # Split to get the same test set as in training
    _, X_test_url, _, y_test_url = train_test_split(X_url, y_url, test_size=0.2, random_state=RANDOM_STATE, stratify=y_url)

    print(f"Loading XGBoost model from: {XGBOOST_MODEL_PATH}")
    try:
        xgboost_model = joblib.load(XGBOOST_MODEL_PATH)
        print("XGBoost model loaded successfully.")
    except FileNotFoundError:
        print(f"Error: XGBoost model not found at {XGBOOST_MODEL_PATH}. Please ensure it exists.")
        return
    except Exception as e:
        print(f"An error occurred while loading XGBoost model: {e}")
        return

    # Make predictions with XGBoost
    y_pred_xgboost = xgboost_model.predict(X_test_url)
    y_proba_xgboost = xgboost_model.predict_proba(X_test_url)[:, 1]
    evaluate_model(y_test_url, y_pred_xgboost, y_proba_xgboost, "XGBoost URL Model")

    # --- LLM Model Evaluation ---
    print("\nLoading cleaned data for LLM evaluation...")
    try:
        llm_df = pd.read_csv(CLEANED_DATA_PATH)
        print("Cleaned data loaded successfully.")
    except FileNotFoundError:
        print(f"Error: Cleaned data file not found at {CLEANED_DATA_PATH}. Please ensure it exists.")
        return
    
    llm_df['label'] = llm_df['label'].astype(int)
    
    # Split to get the same test set as in training
    _, X_test_llm_df, _, y_test_llm = train_test_split(llm_df, llm_df['label'], test_size=0.2, random_state=RANDOM_STATE, stratify=llm_df['label'])

    # Ensure 'body' column is present for LLM
    if 'body' not in X_test_llm_df.columns:
        print(f"Error: 'body' column not found in {CLEANED_DATA_PATH} for LLM evaluation.")
        return

    print(f"Loading LLM model and tokenizer from: {LLM_MODEL_PATH}")
    try:
        llm_model = AutoModelForSequenceClassification.from_pretrained(LLM_MODEL_PATH, local_files_only=True)
        llm_tokenizer = AutoTokenizer.from_pretrained(LLM_MODEL_PATH, local_files_only=True)
        print("LLM model and tokenizer loaded successfully.")
    except FileNotFoundError:
        print(f"Error: LLM model or tokenizer not found at {LLM_MODEL_PATH}. Please ensure it exists.")
        return
    except Exception as e:
        print(f"An error occurred while loading LLM model: {e}")
        return

    # Set model to evaluation mode and move to GPU if available
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    llm_model.to(device)
    llm_model.eval()

    # Tokenize test set
    def tokenize_function(examples):
        return llm_tokenizer([str(x) for x in examples], truncation=True, padding="max_length", max_length=512, return_tensors="pt")

    print("\nMaking predictions with LLM model...")
    y_pred_llm_list = []
    y_proba_llm_list = []

    # Process in batches to avoid OOM errors
    batch_size = 16 # Adjust based on GPU memory
    for i in range(0, len(X_test_llm_df), batch_size):
        batch_texts = X_test_llm_df['body'].iloc[i:i+batch_size].tolist()
        # Handle cases where batch_texts might be empty or contain non-string types
        if not batch_texts or not all(isinstance(t, str) for t in batch_texts):
             # Skip or handle error for problematic batches
            for _ in range(len(batch_texts)):
                y_pred_llm_list.append(0) # Default prediction
                y_proba_llm_list.append(0.5) # Default probability
            continue

        inputs = tokenize_function(batch_texts)
        inputs = {k: v.to(device) for k, v in inputs.items()}

        with torch.no_grad():
            outputs = llm_model(**inputs)
            logits = outputs.logits
            probabilities = torch.softmax(logits, dim=-1)
            predictions = torch.argmax(logits, dim=-1)
            
            y_pred_llm_list.extend(predictions.cpu().numpy())
            y_proba_llm_list.extend(probabilities[:, 1].cpu().numpy())

    y_pred_llm = np.array(y_pred_llm_list)
    y_proba_llm = np.array(y_proba_llm_list)
    
    # Ensure y_test_llm is also a numpy array for consistent comparison
    y_test_llm_np = y_test_llm.to_numpy()

    evaluate_model(y_test_llm_np, y_pred_llm, y_proba_llm, "DistilBERT LLM Model")

    print("\n--- Model Evaluation Complete ---")


if __name__ == "__main__":
    main()

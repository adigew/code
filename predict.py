import streamlit as st
import pandas as pd
import joblib
import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification
import numpy as np
import os
import re
from bs4 import BeautifulSoup
from urllib.parse import urlparse

# --- Configuration ---
XGBOOST_MODEL_PATH = os.path.join("models", "xgboost_url_model.joblib")
LLM_MODEL_PATH = os.path.join("models", "distilbert_phishing_lora", "checkpoints")

# --- Model Loading (with Caching) ---
@st.cache_resource
def load_xgboost_model(path):
    """Loads the trained XGBoost model."""
    return joblib.load(path)

@st.cache_resource
def load_llm_model(path):
    """Loads the fine-tuned LLM model and tokenizer."""
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = AutoModelForSequenceClassification.from_pretrained(path, local_files_only=True)
    tokenizer = AutoTokenizer.from_pretrained(path, local_files_only=True)
    model.to(device)
    model.eval()
    return model, tokenizer, device

# --- Text Preprocessing Functions ---
def clean_text(text):
    """Cleans a string of text by removing HTML tags and normalizing whitespace."""
    if not isinstance(text, str):
        return ""
    try:
        soup = BeautifulSoup(text, "lxml")
        cleaned_text = soup.get_text(separator=" ", strip=True)
        cleaned_text = re.sub(r'\s+', ' ', cleaned_text).strip()
        return cleaned_text
    except Exception:
        return ""

# --- URL Feature Extraction Functions ---
def extract_urls(text):
    """Extracts URLs from a given text."""
    if not isinstance(text, str):
        return []
    url_pattern = re.compile(r'https?://[^\s<>"]+|www\.[^\s<>"]+')
    return url_pattern.findall(text)

def get_url_features(text):
    """Extracts all URL-based features from a given text."""
    urls = extract_urls(text)
    
    num_urls = len(urls)
    avg_url_length = sum(len(u) for u in urls) / len(urls) if urls else 0.0
    
    num_subdomains_max = 0
    has_suspicious_keyword = 0
    has_ip_address_in_url = 0

    if urls:
        suspicious_keywords = ['login', 'signin', 'verify', 'account', 'update', 'secure', 'webscr', 'cmd', 'dispatch']
        num_subdomains_max = max((len(urlparse(u).hostname.split('.')) - 2) for u in urls if urlparse(u).hostname) if any(urlparse(u).hostname for u in urls) else 0
        has_suspicious_keyword = 1 if any(kw in u.lower() for u in urls for kw in suspicious_keywords) else 0
        
        ipv4_pattern = r"^\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}$"
        has_ip_address_in_url = 1 if any(re.match(ipv4_pattern, urlparse(u).hostname) for u in urls if urlparse(u).hostname) else 0

    features = pd.DataFrame([{
        'num_urls': num_urls,
        'avg_url_length': avg_url_length,
        'num_subdomains_max': num_subdomains_max,
        'has_suspicious_keyword': has_suspicious_keyword,
        'has_ip_address_in_url': has_ip_address_in_url
    }])
    return features

# --- Prediction Functions ---
def get_llm_prediction(text, llm_model, llm_tokenizer, device):
    """Gets prediction probabilities from the LLM model for a given text."""
    inputs = llm_tokenizer(text, truncation=True, padding="max_length", max_length=512, return_tensors="pt")
    inputs = {k: v.to(device) for k, v in inputs.items()}

    with torch.no_grad():
        outputs = llm_model(**inputs)
        logits = outputs.logits
        probabilities = torch.softmax(logits, dim=-1)
        return probabilities[:, 1].cpu().item()

def combine_predictions(llm_proba, xgboost_proba, llm_weight=0.8, threshold=0.5):
    """Combines predictions from both models."""
    hybrid_proba = (llm_proba * llm_weight) + (xgboost_proba * (1 - llm_weight))
    return 1 if hybrid_proba >= threshold else 0, hybrid_proba

# --- Main Streamlit App ---
def main():
    """
    Main function for the Phishing Detection Streamlit application.
    """
    st.set_page_config(page_title="Phishing Detector", page_icon="🎣", layout="wide")

    st.title("🎣 Hybrid Phishing Detector")
    st.markdown("This application uses a hybrid of a fine-tuned DistilBERT model and an XGBoost model to classify text as either 'Phishing' or 'Legitimate'.")

    # Load models
    with st.spinner("Loading models..."):
        xgboost_model = load_xgboost_model(XGBOOST_MODEL_PATH)
        llm_model, llm_tokenizer, device = load_llm_model(LLM_MODEL_PATH)

    st.success("Models loaded successfully! Ready for prediction.")
    
    st.markdown("---")

    # User input
    input_text = st.text_area("Enter the text to analyze (e.g., email body):", height=200, 
                              placeholder="Example: Dear customer, we have detected a security issue with your account. Please click here to verify your details: http://example-security-update.com/login")

    if st.button("Analyze Text", type="primary"):
        if not input_text.strip():
            st.warning("Please enter some text to analyze.")
        else:
            with st.spinner("Analyzing..."):
                # Clean text and extract features
                cleaned_text = clean_text(input_text)
                url_features_df = get_url_features(input_text)
                
                # Get predictions
                xgboost_proba = xgboost_model.predict_proba(url_features_df)[:, 1][0]
                llm_proba = get_llm_prediction(cleaned_text, llm_model, llm_tokenizer, device)
                
                # Combine predictions
                final_prediction, final_probability = combine_predictions(llm_proba, xgboost_proba)
                
                st.markdown("---")
                st.header("Analysis Result")
                
                col1, col2 = st.columns(2)
                
                with col1:
                    if final_prediction == 1:
                        st.error("Result: PHISHING (Likely malicious)")
                    else:
                        st.success("Result: LEGITIMATE (Likely benign)")
                
                with col2:
                    st.metric(label="Phishing Probability", value=f"{final_probability:.2%}")
                    st.progress(float(final_probability))

                with st.expander("See detailed model scores"):
                    st.metric(label="LLM Probability", value=f"{llm_proba:.4f}")
                    st.metric(label="XGBoost Probability", value=f"{xgboost_proba:.4f}")

if __name__ == "__main__":
    main()
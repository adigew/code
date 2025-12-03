import joblib
import torch
import pandas as pd
import re
from transformers import AutoTokenizer, AutoModelForCausalLM, BitsAndBytesConfig
from peft import PeftModel
from xai_analyzer import XAIAnalyzer

# --- Configuration ---
XGB_MODEL_PATH = "models_v3/xgboost_phishing_detector.joblib"
BASE_LLM_MODEL_ID = "meta-llama/Meta-Llama-3-8B-Instruct"
FINETUNED_LLM_ADAPTER_PATH = "models_v3/llama3-8b-phishing-detector-qlora"
# Confidence threshold for XGBoost.
# If phishing probability is > HIGH_CONF_THRESHOLD, we classify as phishing.
# If phishing probability is < (1 - HIGH_CONF_THRESHOLD), we classify as legitimate.
# Otherwise, we pass it to the LLM.
HIGH_CONF_THRESHOLD = 0.80

# --- Feature Extraction for XGBoost ---
# This function must create the same features the model was trained on.
def extract_features_for_xgb(email_text: str) -> pd.DataFrame:
    """
    Extracts URL-based and other features from raw email text for XGBoost prediction.
    This mimics the features used during the training of the XGBoost model.
    """
    urls = re.findall(r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\(\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+', email_text)
    
    url_count = len(urls)
    if url_count > 0:
        url_lengths = [len(url) for url in urls]
        url_length_max = max(url_lengths)
        url_length_avg = sum(url_lengths) / url_count
        
        subdomains = [url.split('//')[-1].split('/')[0].count('.') for url in urls]
        url_subdom_max = max(subdomains)
        url_subdom_avg = sum(subdomains) / url_count
    else:
        url_length_max = 0
        url_length_avg = 0
        url_subdom_max = 0
        url_subdom_avg = 0
        
    # For simplicity, attachment features are assumed to be 0 for raw text.
    # A more advanced implementation would parse email headers or MIME types.
    attachment_count = 0
    has_attachments = 0

    # The order of columns MUST match the training data
    feature_names = [
        'url_count', 'url_length_max', 'url_length_avg', 'url_subdom_max',
        'url_subdom_avg', 'attachment_count', 'has_attachments'
    ]
    
    features = pd.DataFrame([[ 
        url_count, url_length_max, url_length_avg, url_subdom_max,
        url_subdom_avg, attachment_count, has_attachments
    ]], columns=feature_names)
    
    return features

# --- Load Models ---
print("Loading all models, this might take a moment...")
# Load XGBoost model
try:
    xgb_model = joblib.load(XGB_MODEL_PATH)
    print("XGBoost model loaded successfully.")
except FileNotFoundError:
    print(f"Error: XGBoost model not found at {XGB_MODEL_PATH}. Please run train_xgboost.py first.")
    exit()

# Load XAI Analyzer
xai_analyzer = XAIAnalyzer()
print("XAI Analyzer initialized.")

# Load LLM (Llama-3 + QLoRA adapters)
quantization_config = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_compute_dtype=torch.bfloat16)
base_model = AutoModelForCausalLM.from_pretrained(
    BASE_LLM_MODEL_ID,
    quantization_config=quantization_config,
    device_map="auto"
)
tokenizer = AutoTokenizer.from_pretrained(BASE_LLM_MODEL_ID)
tokenizer.pad_token = tokenizer.eos_token

try:
    llm_model = PeftModel.from_pretrained(base_model, FINETUNED_LLM_ADAPTER_PATH)
    llm_model = llm_model.merge_and_unload() # Merge adapters for faster inference
    print("Fine-tuned Llama-3 model loaded and merged successfully.")
except Exception as e:
    print(f"Error: Could not load Llama-3 adapters from {FINETUNED_LLM_ADAPTER_PATH}. {e}")
    print("Please ensure the fine-tuning script has been run successfully.")
    exit()

# --- Prediction Logic ---
def predict_email(email_text: str):
    """
    Performs a hybrid prediction on a given email text.
    """
    # --- Tier 1: XGBoost Prediction ---
    xgb_features = extract_features_for_xgb(email_text)
    xgb_proba = xgb_model.predict_proba(xgb_features)[0]
    phishing_proba = xgb_proba[1]

    decision_tier = "Tier 1 (XGBoost)"
    if phishing_proba > HIGH_CONF_THRESHOLD:
        final_prediction = "Phishing"
    elif phishing_proba < (1 - HIGH_CONF_THRESHOLD):
        final_prediction = "Legitimate"
    else:
        # --- Tier 2: Llama-3 Prediction ---
        decision_tier = "Tier 2 (Llama-3)"
        print("XGBoost uncertain. Escalating to Llama-3 for deep analysis...")
        
        system_prompt = "You are a phishing detection expert. Classify the following email content as either 'Phishing' or 'Legitimate'."
        prompt = (
            f"<|begin_of_text|><|start_header_id|>system<|end_header_id|>\n\n{system_prompt}<|eot_id|>
            f"<|start_header_id|>user<|end_header_id|>\n\nEmail Content:{email_text}<|eot_id|>
            f"<|start_header_id|>assistant<|end_header_id|>\n\nClassification:"
        )
        
        inputs = tokenizer(prompt, return_tensors="pt").to(llm_model.device)
        outputs = llm_model.generate(**inputs, max_new_tokens=10, temperature=0.01)
        response_text = tokenizer.decode(outputs[0], skip_special_tokens=True)
        
        # Extract the final classification from the model's output
        llm_output = response_text.split("Classification:")[1].strip()
        if "phishing" in llm_output.lower():
            final_prediction = "Phishing"
        else:
            final_prediction = "Legitimate"

    # --- Tier 3: XAI Explanation ---
    explanation = "N/A"
    if final_prediction == "Phishing":
        explanation = xai_analyzer.generate_explanation(email_text)

    return {
        "Final Prediction": final_prediction,
        "Decision Tier": decision_tier,
        "XGBoost Phishing Probability": f"{phishing_proba:.4f}",
        "XAI Explanation": explanation
    }

# --- Example Usage ---
if __name__ == "__main__":
    # Example 1: Clearly Phishing (should be caught by XGBoost)
    email_phishing = """
    Konu: Banka Hesabınızda Şüpheli Hareket Tespit Edildi! Lütfen hemen doğrulayın.
    Sayın Müşterimiz, Güvenlik sistemimiz, hesabınızda olağandışı bir giriş denemesi tespit etmiştir. 
    Hesabınızın güvenliğini sağlamak amacıyla geçici olarak askıya alınmıştır. 
    Lütfen http://login-bank-validate-user-account.com/verify adresine tıklayarak kimliğinizi doğrulayın.
    """

    # Example 2: Clearly Legitimate (should be cleared by XGBoost)
    email_legitimate = """
    Konu: Yarınki Toplantı Hakkında
    Merhaba,
    Yarın saat 10:00'da yapacağımız proje toplantısının gündemini ekte bulabilirsiniz.
    Lütfen gözden geçirin.
    İyi çalışmalar.
    """

    # Example 3: Ambiguous (might escalate to Llama-3)
    email_ambiguous = """
    Konu: Tebrikler, Amazon alışverişiniz için bir hediye kazandınız!
    Merhaba, son zamanlardaki sadakatiniz için teşekkür ederiz. Size özel bir hediye çeki tanımlandı.
    Ödülünüzü almak ve hesabınıza eklemek için lütfen Amazon hesabınızla giriş yapın.
    """
    
    emails_to_test = {
        "Açık Oltalama E-postası": email_phishing,
        "Meşru E-posta": email_legitimate,
        "Şüpheli E-posta": email_ambiguous
    }

    for name, email in emails_to_test.items():
        print(f"\n--- Analyzing: {name} ---")
        result = predict_email(email)
        print(f"  -> Final Prediction: {result['Final Prediction']}")
        print(f"  -> Decision Tier: {result['Decision Tier']}")
        print(f"  -> XGBoost Phishing Probability: {result['XGBoost Phishing Probability']}")
        if result['Final Prediction'] == 'Phishing':
            print(f"  -> XAI Explanation:\n     {result['XAI Explanation'].replace(chr(10), ' ')}")
        print("--------------------------------" + "-" * len(name))

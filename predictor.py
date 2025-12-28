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
HIGH_CONF_THRESHOLD = 0.80

class HybridPredictor:
    def __init__(self):
        print("Loading all models, this might take a moment...")
        # Load XGBoost model
        try:
            self.xgb_model = joblib.load(XGB_MODEL_PATH)
            print("XGBoost model loaded successfully.")
        except FileNotFoundError:
            print(f"Error: XGBoost model not found at {XGB_MODEL_PATH}. Please run train_xgboost.py first.")
            exit()

        # Load XAI Analyzer
        self.xai_analyzer = XAIAnalyzer()
        print("XAI Analyzer initialized.")

        # Load LLM (Llama-3 + QLoRA adapters)
        quantization_config = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_compute_dtype=torch.bfloat16)
        base_model = AutoModelForCausalLM.from_pretrained(
            BASE_LLM_MODEL_ID,
            quantization_config=quantization_config,
            device_map="auto"
        )
        self.tokenizer = AutoTokenizer.from_pretrained(BASE_LLM_MODEL_ID)
        self.tokenizer.pad_token = self.tokenizer.eos_token

        try:
            self.llm_model = PeftModel.from_pretrained(base_model, FINETUNED_LLM_ADAPTER_PATH)
            self.llm_model = self.llm_model.merge_and_unload() # Merge adapters for faster inference
            print("Fine-tuned Llama-3 model loaded and merged successfully.")
        except Exception as e:
            print(f"Error: Could not load Llama-3 adapters from {FINETUNED_LLM_ADAPTER_PATH}. {e}")
            print("Please ensure the fine-tuning script has been run successfully.")
            exit()

    def extract_features_for_xgb(self, email_text: str) -> pd.DataFrame:
        urls = re.findall(r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*(),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+', email_text)
        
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
            
        attachment_count = 0
        has_attachments = 0

        feature_names = [
            'url_count', 'url_length_max', 'url_length_avg', 'url_subdom_max',
            'url_subdom_avg', 'attachment_count', 'has_attachments'
        ]
        
        features = pd.DataFrame([[ 
            url_count, url_length_max, url_length_avg, url_subdom_max,
            url_subdom_avg, attachment_count, has_attachments
        ]], columns=feature_names)
        
        return features

    def predict_email(self, email_text: str):
        xgb_features = self.extract_features_for_xgb(email_text)
        xgb_proba = self.xgb_model.predict_proba(xgb_features)[0]
        phishing_proba = xgb_proba[1]

        decision_tier = "Tier 1 (XGBoost)"
        llm_phishing_prob = "N/A"
        if phishing_proba > HIGH_CONF_THRESHOLD:
            final_prediction = "Phishing"
        elif phishing_proba < (1 - HIGH_CONF_THRESHOLD):
            final_prediction = "Legitimate"
        else:
            decision_tier = "Tier 2 (Llama-3)"
            print("XGBoost uncertain. Escalating to Llama-3 for deep analysis...")
            
            system_prompt = "You are a phishing detection expert. Classify the following email content as either 'Phishing' or 'Legitimate'."
            prompt = (
                f"<|begin_of_text|><|start_header_id|>system<|end_header_id|>\n\n{system_prompt}<|eot_id|>"
                f"<|start_header_id|>user<|end_header_id|>\n\nEmail Content:{email_text}<|eot_id|>"
                f"<|start_header_id|>assistant<|end_header_id|>\n\nClassification:"
            )
            
            inputs = self.tokenizer(prompt, return_tensors="pt").to(self.llm_model.device)
            
            # Generate output and get scores
            with torch.no_grad():
                outputs = self.llm_model.generate(
                    **inputs,
                    max_new_tokens=10,
                    temperature=0.01,
                    output_scores=True,
                    return_dict_in_generate=True
                )

            # Calculate probabilities from scores
            scores = outputs.scores[0][0] # Scores for the first generated token
            probs = torch.softmax(scores, dim=-1)

            # Get top 10 tokens and their probabilities
            top_k_probs, top_k_indices = torch.topk(probs, 10)
            top_k_tokens = self.tokenizer.convert_ids_to_tokens(top_k_indices)
            
            print("Top 10 predicted tokens:")
            for token, prob in zip(top_k_tokens, top_k_probs):
                print(f"Token: {token}, Probability: {prob.item():.4f}")

            # Get token IDs for 'Phishing' and 'Legitimate'
            phishing_token_id = self.tokenizer.encode("Phishing", add_special_tokens=False)[0]
            legitimate_token_id = self.tokenizer.encode("Legitimate", add_special_tokens=False)[0]
            
            # Also get the token IDs with a leading space
            phishing_token_id_with_space = self.tokenizer.encode(" Phishing", add_special_tokens=False)[0]
            legitimate_token_id_with_space = self.tokenizer.encode(" Legitimate", add_special_tokens=False)[0]

            # Get probabilities
            prob_phishing = probs[phishing_token_id].item()
            prob_legitimate = probs[legitimate_token_id].item()

            prob_phishing_with_space = probs[phishing_token_id_with_space].item()
            prob_legitimate_with_space = probs[legitimate_token_id_with_space].item()

            print(f"Prob 'Phishing': {prob_phishing:.4f}, Prob ' Phishing': {prob_phishing_with_space:.4f}")
            print(f"Prob 'Legitimate': {prob_legitimate:.4f}, Prob ' Legitimate': {prob_legitimate_with_space:.4f}")

            # Use the max probability for each class
            max_prob_phishing = max(prob_phishing, prob_phishing_with_space)
            max_prob_legitimate = max(prob_legitimate, prob_legitimate_with_space)

            # Determine prediction and probability
            if max_prob_phishing > max_prob_legitimate:
                final_prediction = "Phishing"
                llm_phishing_prob = f"{max_prob_phishing:.4f}"
            else:
                final_prediction = "Legitimate"
                llm_phishing_prob = f"{max_prob_phishing:.4f}" # still show phishing prob for consistency
            
            print(f"Final prediction: {final_prediction}")

        explanation = "N/A"
        if final_prediction == "Phishing":
            explanation = self.xai_analyzer.generate_explanation(email_text)

        return {
            "Final Prediction": final_prediction,
            "Decision Tier": decision_tier,
            "XGBoost Phishing Probability": f"{phishing_proba:.4f}",
            "LLM Phishing Probability": llm_phishing_prob,
            "XAI Explanation": explanation
        }

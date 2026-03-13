import os
os.environ["HF_HUB_DISABLE_SSL_VERIFY"] = "1"
import time
import json
import torch
import pandas as pd
from tqdm import tqdm
from transformers import AutoTokenizer, AutoModelForCausalLM, BitsAndBytesConfig
from sklearn.metrics import accuracy_score, precision_recall_fscore_support

def generate_prompt(text):
    return f"""Analyze the following email and determine if it is Phishing (1) or Legitimate (0).
Provide ONLY the number 1 or 0 as your response.

Email:
{text}

Prediction: """

import argparse

def evaluate_model():
    parser = argparse.ArgumentParser(description="Evaluate Phi-4 model in zero-shot mode.")
    parser.add_argument("--limit", type=int, default=None, help="Limit number of samples for testing.")
    args = parser.parse_args()

    model_id = "microsoft/Phi-4-mini-instruct"
    datasets = {
        "mixed": "datasets/final/test_mixed.csv",
        "turkish": "datasets/final/test_turkish.csv"
    }
    output_dir = "reports/evaluation/decoder_only/base"
    
    print(f"Loading {model_id} (Zero-Shot Baseline)...")
    
    tokenizer = AutoTokenizer.from_pretrained(model_id, trust_remote_code=True)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    
    print("Applying 4-bit Quantization (3.8B model optimization)...")
    quant_config = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_compute_dtype=torch.bfloat16,
        bnb_4bit_use_double_quant=True,
        bnb_4bit_quant_type="nf4"
    )
    model = AutoModelForCausalLM.from_pretrained(model_id, quantization_config=quant_config, device_map="auto", trust_remote_code=True, attn_implementation="eager")
    
    model.eval()
    os.makedirs(output_dir, exist_ok=True)

    for ds_name, dataset_path in datasets.items():
        print(f"\n--- Evaluating on {ds_name} dataset (Zero-Shot Baseline - Phi-4) ---")
        start_time = time.time()
        df = pd.read_csv(dataset_path)
        
        if args.limit:
            print(f"Limiting to {args.limit} samples (Smoke Test mode)")
            df = df.head(args.limit)
            
        y_true = df['label'].tolist()
        y_pred = []
        
        for index, row in tqdm(df.iterrows(), total=len(df)):
            prompt = generate_prompt(row['text'])
            inputs = tokenizer(prompt, return_tensors="pt", truncation=True, max_length=768).to(model.device)
            
            with torch.no_grad():
                # Phi models can be sensitive to pad_token_id
                outputs = model.generate(**inputs, max_new_tokens=5, pad_token_id=tokenizer.eos_token_id, do_sample=False)
                
            predicted_text = tokenizer.decode(outputs[0], skip_special_tokens=True).split("Prediction:")[-1].strip()
            
            if "1" in predicted_text and "0" not in predicted_text: pred = 1
            elif "0" in predicted_text and "1" not in predicted_text: pred = 0
            elif predicted_text.startswith("1"): pred = 1
            elif predicted_text.startswith("0"): pred = 0
            else: pred = -1
                
            y_pred.append(pred)

        end_time = time.time()
        
        valid_indices = [i for i, p in enumerate(y_pred) if p != -1]
        y_true_valid = [y_true[i] for i in valid_indices]
        y_pred_valid = [y_pred[i] for i in valid_indices]
        
        if len(y_true_valid) > 0:
            precision, recall, f1, _ = precision_recall_fscore_support(y_true_valid, y_pred_valid, average='binary', zero_division=0)
            accuracy = accuracy_score(y_true_valid, y_pred_valid)
        else:
            precision, recall, f1, accuracy = 0, 0, 0, 0
            
        max_memory_allocated = torch.cuda.max_memory_allocated() / (1024 ** 3) if torch.cuda.is_available() else 0
        
        results = {
            "model_id": model_id,
            "dataset": ds_name,
            "quantization_4bit": True,
            "metrics": {
                "accuracy": accuracy, 
                "f1_score": f1, 
                "format_errors": len(df) - len(valid_indices),
                "total_samples": len(df)
            },
            "performance": {
                "total_inference_time_sec": end_time - start_time, 
                "max_vram_allocated_gb": max_memory_allocated
            }
        }
        
        out_file = os.path.join(output_dir, f"phi_4_mini_instruct_zeroshot_{ds_name}.json")
        with open(out_file, "w") as f:
            json.dump(results, f, indent=4)
            
        print(f"F1 Score ({ds_name}): {f1:.4f} | Accuracy: {accuracy:.4f} | VRAM: {max_memory_allocated:.2f} GB")

if __name__ == "__main__":
    evaluate_model()


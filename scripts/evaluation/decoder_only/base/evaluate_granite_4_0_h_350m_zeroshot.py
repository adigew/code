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

def evaluate_model():
    model_id = "ibm-granite/granite-4.0-h-350m"
    datasets = {
        "mixed": "datasets/final/test_mixed.csv",
        "turkish": "datasets/final/test_turkish.csv"
    }
    output_dir = "reports/evaluation/decoder_only/base"
    
    # 4-bit is safer for laptop VRAM stability during batch inference
    use_4bit = True
    
    print(f"Loading {model_id} (Zero-Shot Baseline)...")
    
    tokenizer = AutoTokenizer.from_pretrained(model_id, trust_remote_code=True)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    
    if use_4bit:
        print("Applying 4-bit Quantization...")
        quant_config = BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_compute_dtype=torch.bfloat16,
            bnb_4bit_use_double_quant=True,
            bnb_4bit_quant_type="nf4"
        )
        model = AutoModelForCausalLM.from_pretrained(
            model_id, 
            quantization_config=quant_config, 
            device_map="auto", 
            trust_remote_code=True
        )
    else:
        print("Loading in native 16-bit precision...")
        model = AutoModelForCausalLM.from_pretrained(
            model_id, 
            torch_dtype=torch.bfloat16, 
            device_map="auto", 
            trust_remote_code=True
        )
    
    model.eval()
    os.makedirs(output_dir, exist_ok=True)

    for ds_name, dataset_path in datasets.items():
        print(f"\n--- Evaluating on {ds_name} dataset (Zero-Shot) ---")
        start_time = time.time()
        df = pd.read_csv(dataset_path)
        y_true = df['label'].tolist()
        y_pred = []
        
        for index, row in tqdm(df.iterrows(), total=len(df)):
            prompt = generate_prompt(row['text'])
            # Enforce 768 truncation for naive Mamba-2 stability
            inputs = tokenizer(
                prompt, 
                return_tensors="pt", 
                truncation=True, 
                max_length=768
            ).to(model.device)
            
            with torch.no_grad():
                outputs = model.generate(
                    **inputs, 
                    max_new_tokens=2, # Only 1 or 0 needed
                    pad_token_id=tokenizer.eos_token_id, 
                    do_sample=False
                )
                
            predicted_text = tokenizer.decode(outputs[0], skip_special_tokens=True).split("Prediction:")[-1].strip()
            
            # Robust parsing for 1 or 0
            if "1" in predicted_text and "0" not in predicted_text: pred = 1
            elif "0" in predicted_text and "1" not in predicted_text: pred = 0
            elif predicted_text.startswith("1"): pred = 1
            elif predicted_text.startswith("0"): pred = 0
            else: pred = -1 # Format error
                
            y_pred.append(pred)
            
            # Periodic cache clearing for stable naive implementation
            if index % 50 == 0:
                torch.cuda.empty_cache()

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
            "quantization_4bit": use_4bit,
            "metrics": {
                "accuracy": float(accuracy), 
                "precision": float(precision),
                "recall": float(recall),
                "f1_score": float(f1), 
                "format_errors": len(df) - len(valid_indices),
                "total_samples": len(df)
            },
            "performance": {
                "total_inference_time_sec": float(end_time - start_time), 
                "max_vram_allocated_gb": float(max_memory_allocated)
            }
        }
        
        out_file = os.path.join(output_dir, f"granite_4_0_h_350m_zeroshot_{ds_name}.json")
        with open(out_file, "w") as f:
            json.dump(results, f, indent=4)
            
        print(f"F1 Score ({ds_name}): {f1:.4f} | Accuracy: {accuracy:.4f} | Errors: {len(df) - len(valid_indices)}")

if __name__ == "__main__":
    evaluate_model()

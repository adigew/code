import os
os.environ["HF_HUB_DISABLE_SSL_VERIFY"] = "1"
import time
import json
import torch
import pandas as pd
from tqdm import tqdm
from transformers import AutoTokenizer, AutoModelForCausalLM, BitsAndBytesConfig
from peft import PeftModel
from sklearn.metrics import accuracy_score, precision_recall_fscore_support

def generate_prompt(text):
    return f"""Analyze the following email and determine if it is Phishing (1) or Legitimate (0).
Provide ONLY the number 1 or 0 as your response.

Email:
{text}

Prediction: """

def evaluate_model():
    base_model_id = "LiquidAI/LFM2.5-1.2B-Instruct"
    adapter_path = "models_v3/decoder_only/fine_tune/lfm2_5_1_2b_instruct_lora"
    datasets = {
        "mixed": "datasets/final/test_mixed.csv",
        "turkish": "datasets/final/test_turkish.csv"
    }
    output_dir = "reports/evaluation/decoder_only/fine_tune"
    use_4bit = True # Standard comparison requirement
    
    print(f"Loading base model {base_model_id}...")
    
    tokenizer = AutoTokenizer.from_pretrained(base_model_id, trust_remote_code=True)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    
    bnb_config = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_compute_dtype=torch.bfloat16,
        bnb_4bit_use_double_quant=True,
        bnb_4bit_quant_type="nf4"
    )
    
    base_model = AutoModelForCausalLM.from_pretrained(
        base_model_id, 
        quantization_config=bnb_config, 
        device_map="auto", 
        trust_remote_code=True
    )
    
    print(f"Loading Peft adapters from {adapter_path}...")
    model = PeftModel.from_pretrained(base_model, adapter_path)
    model.eval()
    
    os.makedirs(output_dir, exist_ok=True)

    for ds_name, dataset_path in datasets.items():
        print(f"\n--- Evaluating on {ds_name} dataset (Fine-tuned LFM2.5-1.2B) ---")
        start_time = time.time()
        df = pd.read_csv(dataset_path)
        y_true = df['label'].tolist()
        y_pred = []
        
        for index, row in tqdm(df.iterrows(), total=len(df)):
            prompt = generate_prompt(row['text'])
            # Enforcing max_length 768 for fair comparison
            inputs = tokenizer(prompt, return_tensors="pt", truncation=True, max_length=768).to(model.device)
            
            with torch.no_grad():
                outputs = model.generate(**inputs, max_new_tokens=5, pad_token_id=tokenizer.eos_token_id, do_sample=False)
                
            predicted_text = tokenizer.decode(outputs[0], skip_special_tokens=True).split("Prediction:")[-1].strip()
            
            # Simple extractor for 0/1
            if "1" in predicted_text and "0" not in predicted_text: pred = 1
            elif "0" in predicted_text and "1" not in predicted_text: pred = 0
            elif predicted_text.startswith("1"): pred = 1
            elif predicted_text.startswith("0"): pred = 0
            else: pred = -1 # Format error
                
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
            "model_id": base_model_id,
            "adapter_path": adapter_path,
            "dataset": ds_name,
            "metrics": {
                "accuracy": accuracy, 
                "f1_score": f1, 
                "precision": precision,
                "recall": recall,
                "format_errors": len(df) - len(valid_indices),
                "total_samples": len(df)
            },
            "performance": {
                "total_inference_time_sec": end_time - start_time, 
                "max_vram_allocated_gb": max_memory_allocated
            }
        }
        
        out_file = os.path.join(output_dir, f"lfm2_5_1_2b_instruct_finetuned_{ds_name}.json")
        with open(out_file, "w") as f:
            json.dump(results, f, indent=4)
            
        print(f"F1 Score ({ds_name}): {f1:.4f} | Accuracy: {accuracy:.4f} | VRAM: {max_memory_allocated:.2f} GB")

if __name__ == "__main__":
    evaluate_model()

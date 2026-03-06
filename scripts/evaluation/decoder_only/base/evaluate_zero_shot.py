import os
os.environ['HF_HUB_DISABLE_SSL_VERIFY'] = '1'
import time
import json
import torch
import pandas as pd
from tqdm import tqdm
from transformers import AutoTokenizer, AutoModelForCausalLM
from sklearn.metrics import accuracy_score, precision_recall_fscore_support

def generate_prompt(text):
    return f"""Analyze the following email and determine if it is Phishing (1) or Legitimate (0).
Provide ONLY the number 1 or 0 as your response.

Email:
{text}

Prediction: """

def evaluate_model(model_id, dataset_path, output_dir):
    print(f"Loading {model_id} in 16-bit precision...")
    
    # Track metrics
    start_time = time.time()
    
    tokenizer = AutoTokenizer.from_pretrained(model_id)
    # Using bfloat16 to fit thesis narrative of low-resource constraint handling without performance destruction
    model = AutoModelForCausalLM.from_pretrained(model_id, torch_dtype=torch.bfloat16, device_map="auto")
    
    print(f"Loading dataset from {dataset_path}...")
    df = pd.read_csv(dataset_path)
    # Using a small subset first for quick thesis iteration/testing if needed (Optional: uncomment for full run)
    # df = df.head(100) 
    
    y_true = df['label'].tolist()
    y_pred = []
    
    print(f"Starting Zero-Shot Inference on {len(df)} samples...")
    
    total_samples = len(df)
    for index, row in tqdm(df.iterrows(), total=total_samples):
        prompt = generate_prompt(row['text'])
        inputs = tokenizer(prompt, return_tensors="pt").to(model.device)
        
        with torch.no_grad():
            outputs = model.generate(**inputs, max_new_tokens=5, pad_token_id=tokenizer.eos_token_id)
            
        full_output = tokenizer.decode(outputs[0], skip_special_tokens=True)
        # Extract everything after "Prediction: "
        predicted_text = full_output.split("Prediction:")[-1].strip()
        
        # Try to parse 0 or 1
        if "1" in predicted_text and "0" not in predicted_text:
            pred = 1
        elif "0" in predicted_text and "1" not in predicted_text:
            pred = 0
        elif predicted_text.startswith("1"):
             pred = 1
        elif predicted_text.startswith("0"):
             pred = 0
        else:
             pred = -1 # Format Error
            
        y_pred.append(pred)

    end_time = time.time()
    
    # Filter valid predictions for evaluation
    valid_indices = [i for i, p in enumerate(y_pred) if p != -1]
    y_true_valid = [y_true[i] for i in valid_indices]
    y_pred_valid = [y_pred[i] for i in valid_indices]
    
    format_errors = total_samples - len(valid_indices)
    
    precision, recall, f1, _ = precision_recall_fscore_support(y_true_valid, y_pred_valid, average='binary', zero_division=0)
    accuracy = accuracy_score(y_true_valid, y_pred_valid)
    
    total_latency = end_time - start_time
    avg_latency = total_latency / total_samples
    
    max_memory_allocated = torch.cuda.max_memory_allocated() / (1024 ** 3) if torch.cuda.is_available() else 0
    max_memory_reserved = torch.cuda.max_memory_reserved() / (1024 ** 3) if torch.cuda.is_available() else 0

    results = {
        "model_id": model_id,
        "dataset": dataset_path,
        "total_samples": total_samples,
        "metrics": {
            "accuracy": accuracy,
            "precision": precision,
            "recall": recall,
            "f1_score": f1,
            "format_errors": format_errors
        },
        "performance": {
            "total_inference_time_sec": total_latency,
            "avg_latency_per_sample_sec": avg_latency,
            "max_vram_allocated_gb": max_memory_allocated,
            "max_vram_reserved_gb": max_memory_reserved
        }
    }
    
    os.makedirs(output_dir, exist_ok=True)
    report_file = os.path.join(output_dir, f"{model_id.split('/')[-1]}_zeroshot_results.json")
    
    with open(report_file, "w") as f:
        json.dump(results, f, indent=4)
        
    print(f"\n--- Evaluation Complete ---")
    print(f"F1 Score: {f1:.4f} | Accuracy: {accuracy:.4f}")
    print(f"Format Errors: {format_errors} ({format_errors/total_samples:.1%})")
    print(f"Avg Latency: {avg_latency:.4f} sec/sample")
    print(f"Max VRAM Allocated: {max_memory_allocated:.2f} GB")
    print(f"Results saved to {report_file}")

if __name__ == "__main__":
    MODEL = "google/gemma-3-270m-it"
    # We will test on the smaller Turkish test set first as a proof of concept
    DATASET = "datasets/final/test_turkish.csv"
    OUTPUT = "reports/evaluation/decoder_only/base"
    evaluate_model(MODEL, DATASET, OUTPUT)

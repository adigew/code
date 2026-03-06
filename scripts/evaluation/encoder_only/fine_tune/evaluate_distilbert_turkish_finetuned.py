import os
os.environ["HF_HUB_DISABLE_SSL_VERIFY"] = "1"
import time
import json
import torch
import pandas as pd
from tqdm import tqdm
from transformers import AutoTokenizer, AutoModelForSequenceClassification, pipeline
from sklearn.metrics import accuracy_score, precision_recall_fscore_support

def evaluate_encoder():
    base_model_id = "dbmdz/distilbert-base-turkish-cased"
    finetuned_model_dir = "models_v3/encoder_only/fine_tune/distilbert_turkish"
    output_dir = "reports/evaluation/encoder_only/fine_tune"
    
    datasets = {
        "mixed": "datasets/final/test_mixed.csv",
        "turkish": "datasets/final/test_turkish.csv"
    }
    
    print(f"Loading Fine-tuned model from {finetuned_model_dir}...")
    
    # Load tokenizer from base to ensure special tokens match
    tokenizer = AutoTokenizer.from_pretrained(base_model_id, trust_remote_code=True)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token if tokenizer.eos_token else "[PAD]"
        
    # Load the fine-tuned model
    model = AutoModelForSequenceClassification.from_pretrained(
        finetuned_model_dir,
        device_map="auto" # Distribute across GPU(s) if applicable
    )
    
    # Setup Pipeline for fast batch inference
    device = 0 if torch.cuda.is_available() else -1
    classifier = pipeline("text-classification", model=model, tokenizer=tokenizer, device=device, truncation=True, max_length=512)
    
    os.makedirs(output_dir, exist_ok=True)

    for ds_name, dataset_path in datasets.items():
        print(f"\n--- Evaluating on {ds_name} dataset ---")
        start_time = time.time()
        
        df = pd.read_csv(dataset_path)
        y_true = df['label'].tolist()
        texts = df['text'].tolist()
        y_pred = []
        
        print(f"Starting Inference on {len(texts)} samples...")
        
        # We run the pipeline in batches
        BATCH_SIZE = 32
        results_out = []
        
        for i in tqdm(range(0, len(texts), BATCH_SIZE)):
            batch_texts = texts[i:i+BATCH_SIZE]
            preds = classifier(batch_texts)
            results_out.extend(preds)
            
        # Parse the output [{'label': 'PHISHING', 'score': 0.99}, ...]
        for pred in results_out:
            predict_str = pred['label'].upper()
            if predict_str == "PHISHING" or predict_str == "LABEL_1":
                y_pred.append(1)
            elif predict_str == "LEGITIMATE" or predict_str == "LABEL_0":
                y_pred.append(0)
            else:
                print(f"Unknown label predicted: {predict_str}")
                y_pred.append(-1) # Safety fallback
                
        end_time = time.time()
        
        valid_indices = [i for i, p in enumerate(y_pred) if p != -1]
        y_true_valid = [y_true[i] for i in valid_indices]
        y_pred_valid = [y_pred[i] for i in valid_indices]
        
        precision, recall, f1, _ = precision_recall_fscore_support(y_true_valid, y_pred_valid, average='binary', zero_division=0)
        accuracy = accuracy_score(y_true_valid, y_pred_valid)
        
        max_memory_allocated = torch.cuda.max_memory_allocated() / (1024 ** 3) if torch.cuda.is_available() else 0
        
        results = {
            "model_id": base_model_id,
            "finetuned_path": finetuned_model_dir,
            "dataset": ds_name,
            "metrics": {"accuracy": accuracy, "f1_score": f1, "format_errors": len(df) - len(valid_indices)},
            "performance": {"total_inference_time_sec": end_time - start_time, "max_vram_allocated_gb": max_memory_allocated}
        }
        
        out_file = os.path.join(output_dir, f"distilbert_turkish_finetuned_{ds_name}.json")
        with open(out_file, "w") as f:
            json.dump(results, f, indent=4)
            
        print(f"F1 Score ({ds_name}): {f1:.4f} | Accuracy: {accuracy:.4f} | VRAM: {max_memory_allocated:.2f} GB")

if __name__ == "__main__":
    evaluate_encoder()

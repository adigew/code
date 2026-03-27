import os
os.environ["HF_HUB_DISABLE_SSL_VERIFY"] = "1"
import time
import json
import torch
import pandas as pd
from tqdm import tqdm
from transformers import AutoTokenizer, AutoModelForSequenceClassification
from sklearn.metrics import accuracy_score, precision_recall_fscore_support

def evaluate_encoder():
    model_id = "dbmdz/bert-base-turkish-cased"
    tuned_model_path = "models_v3/encoder_only/fine_tune/berturk"
    datasets = {
        "mixed": "datasets/final/test_mixed.csv",
        "turkish": "datasets/final/test_turkish.csv"
    }
    output_dir = "reports/evaluation/encoder_only/fine_tune"
    use_4bit = False # Encoders run natively
    
    print(f"Loading Fine-Tuned Sequence Classification model from {tuned_model_path}...")
    
    tokenizer = AutoTokenizer.from_pretrained(tuned_model_path)
    model = AutoModelForSequenceClassification.from_pretrained(
        tuned_model_path,
        trust_remote_code=True,
        device_map="auto"
    )
    
    model.eval()
    os.makedirs(output_dir, exist_ok=True)

    for ds_name, dataset_path in datasets.items():
        print(f"\n--- Evaluating on {ds_name} dataset (Fine-tuned BERTurk) ---")
        start_time = time.time()
        df = pd.read_csv(dataset_path)
        y_true = df['label'].tolist()
        y_pred = []
        
        for index, row in tqdm(df.iterrows(), total=len(df)):
            # Encoders do not need the prompt template, just the raw email text
            inputs = tokenizer(
                row['text'], 
                return_tensors="pt", 
                truncation=True, 
                max_length=512
            ).to(model.device)
            
            with torch.no_grad():
                outputs = model(**inputs)
                
            # Get the highest probability class
            logits = outputs.logits
            pred = torch.argmax(logits, dim=-1).item()
            y_pred.append(pred)

        end_time = time.time()
        
        precision, recall, f1, _ = precision_recall_fscore_support(y_true, y_pred, average='binary', zero_division=0)
        accuracy = accuracy_score(y_true, y_pred)
            
        max_memory_allocated = torch.cuda.max_memory_allocated() / (1024 ** 3) if torch.cuda.is_available() else 0
        
        results = {
            "model_id": model_id,
            "tuned_model_path": tuned_model_path,
            "dataset": ds_name,
            "metrics": {
                "accuracy": accuracy, 
                "f1_score": f1, 
                "precision": precision,
                "recall": recall,
                "format_errors": 0, # Encoders mathematically cannot map outside 0/1 classes
                "total_samples": len(df)
            },
            "performance": {
                "total_inference_time_sec": end_time - start_time, 
                "max_vram_allocated_gb": max_memory_allocated
            }
        }
        
        out_file = os.path.join(output_dir, f"berturk_finetuned_{ds_name}.json")
        with open(out_file, "w") as f:
            json.dump(results, f, indent=4)
            
        print(f"F1 Score ({ds_name}): {f1:.4f} | Accuracy: {accuracy:.4f} | VRAM: {max_memory_allocated:.2f} GB")

if __name__ == "__main__":
    evaluate_encoder()

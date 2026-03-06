import os
import pandas as pd

try:
    df = pd.read_excel('models.xlsx', sheet_name='Encoder Only')
except Exception as e:
    print(f"Error reading Excel sheet: {e}")
    exit(1)

# Ensure directories exist
finetune_dir = 'scripts/training/encoder_only/fine_tune'
ft_eval_dir = 'scripts/evaluation/encoder_only/fine_tune'

os.makedirs(finetune_dir, exist_ok=True)
os.makedirs(ft_eval_dir, exist_ok=True)

# ---------------------------------------------------------
# FINE-TUNING SCRIPT TEMPLATE FOR ENCODERS
# ---------------------------------------------------------
ENCODER_FINETUNE_TEMPLATE = """import os
os.environ["HF_HUB_DISABLE_SSL_VERIFY"] = "1"
import time
import torch
import pandas as pd
from datasets import Dataset
import evaluate
import numpy as np
from transformers import (
    AutoTokenizer, 
    AutoModelForSequenceClassification, 
    TrainingArguments, 
    Trainer,
    DataCollatorWithPadding
)

# --- Configuration Constants ---
MODEL_ID = "%s"
OUTPUT_DIR = "models_v3/encoder_only/fine_tune/%s"
MAX_SEQ_LENGTH = 512 # Standard for BERT-based models

# Custom class mapping
id2label = {0: "LEGITIMATE", 1: "PHISHING"}
label2id = {"LEGITIMATE": 0, "PHISHING": 1}

# Metric loader
metric = evaluate.load("f1", "accuracy")

def compute_metrics(eval_pred):
    logits, labels = eval_pred
    predictions = np.argmax(logits, axis=-1)
    
    # Calculate Accuracy and Macro F1
    from sklearn.metrics import accuracy_score, precision_recall_fscore_support
    precision, recall, f1, _ = precision_recall_fscore_support(labels, predictions, average='binary', zero_division=0)
    acc = accuracy_score(labels, predictions)
    
    return {"accuracy": acc, "f1": f1, "precision": precision, "recall": recall}

def finetune_encoder():
    print(f"Initializing {MODEL_ID} for Sequence Classification...")
    
    tokenizer = AutoTokenizer.from_pretrained(MODEL_ID, trust_remote_code=True)
    
    # For models that don't have a pad token defined (like some RoBERTa variants)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token if tokenizer.eos_token else "[PAD]"

    model = AutoModelForSequenceClassification.from_pretrained(
        MODEL_ID, 
        num_labels=2, 
        id2label=id2label, 
        label2id=label2id,
        trust_remote_code=True
    )

    print("Loading datasets...")
    train_df = pd.read_csv("datasets/final/train.csv")
    val_df = pd.read_csv("datasets/final/val.csv")

    def preprocess_function(examples):
        return tokenizer(examples["text"], truncation=True, max_length=MAX_SEQ_LENGTH)

    train_dataset = Dataset.from_pandas(train_df).map(preprocess_function, batched=True)
    val_dataset = Dataset.from_pandas(val_df).map(preprocess_function, batched=True)

    data_collator = DataCollatorWithPadding(tokenizer=tokenizer)

    training_args = TrainingArguments(
        output_dir=os.path.join(OUTPUT_DIR, "checkpoints"),
        learning_rate=2e-5, # Standard LR for fine-tuning Encoders
        per_device_train_batch_size=16, # Larger batch size than LLMs
        per_device_eval_batch_size=16,
        num_train_epochs=3,
        weight_decay=0.01,
        eval_strategy="epoch",
        save_strategy="epoch",
        load_best_model_at_end=True,
        metric_for_best_model="f1",
        logging_steps=50,
        fp16=torch.cuda.is_available(), # Use Mixed Precision if GPU allows
        seed=42
    )

    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=train_dataset,
        eval_dataset=val_dataset,
        tokenizer=tokenizer,
        data_collator=data_collator,
        compute_metrics=compute_metrics,
    )

    print("Starting Training...")
    start_time = time.time()
    trainer.train()
    print(f"Training Complete! Time Taken: {time.time() - start_time:.2f}s")

    print(f"Saving Fine-Tuned Model to {OUTPUT_DIR}...")
    trainer.save_model(OUTPUT_DIR)
    print("Done!")

if __name__ == "__main__":
    finetune_encoder()
"""

# ---------------------------------------------------------
# EVALUATION SCRIPT TEMPLATE FOR ENCODERS
# ---------------------------------------------------------
ENCODER_EVAL_TEMPLATE = """import os
os.environ["HF_HUB_DISABLE_SSL_VERIFY"] = "1"
import time
import json
import torch
import pandas as pd
from tqdm import tqdm
from transformers import AutoTokenizer, AutoModelForSequenceClassification, pipeline
from sklearn.metrics import accuracy_score, precision_recall_fscore_support

def evaluate_encoder():
    base_model_id = "%s"
    finetuned_model_dir = "models_v3/encoder_only/fine_tune/%s"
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
        print(f"\\n--- Evaluating on {ds_name} dataset ---")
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
        
        out_file = os.path.join(output_dir, f"%s_finetuned_{ds_name}.json")
        with open(out_file, "w") as f:
            json.dump(results, f, indent=4)
            
        print(f"F1 Score ({ds_name}): {f1:.4f} | Accuracy: {accuracy:.4f} | VRAM: {max_memory_allocated:.2f} GB")

if __name__ == "__main__":
    evaluate_encoder()
"""

counter = 0

for idx, row in df.iterrows():
    # Only parse valid Model names
    if pd.isna(row.get('Model')): continue
    
    model_id = str(row['Link']).strip()
    if pd.isna(model_id) or model_id == 'nan': continue
        
    model_name = str(row['Model']).strip()
    safe_name = model_name.replace(' ', '_').replace('.', '_').replace('-', '_').lower()
    
    # Write Fine-Tune Script
    ft_path = os.path.join(finetune_dir, f"finetune_{safe_name}.py")
    with open(ft_path, 'w', encoding='utf-8') as f:
        f.write(ENCODER_FINETUNE_TEMPLATE % (model_id, safe_name))
        
    # Write Fine-Tuned Evaluation Script
    ft_eval_path = os.path.join(ft_eval_dir, f"evaluate_{safe_name}_finetuned.py")
    with open(ft_eval_path, 'w', encoding='utf-8') as f:
        f.write(ENCODER_EVAL_TEMPLATE % (model_id, safe_name, safe_name))

    counter += 1

print(f"Successfully generated Train and Test scripts for {counter} Encoder-Only models.")

import os
import time
os.environ["HF_HUB_DISABLE_SSL_VERIFY"] = "1"
import torch
import pandas as pd
from datasets import Dataset
from transformers import (
    AutoTokenizer, 
    AutoModelForSequenceClassification, 
    TrainingArguments, 
    Trainer
)
from sklearn.metrics import accuracy_score, precision_recall_fscore_support

# --- Configuration Constants ---
MODEL_ID = "answerdotai/ModernBERT-large"
OUTPUT_DIR = "models_v3/encoder_only/fine_tune/modernbert_large"
MAX_SEQ_LENGTH = 512 # Retaining the 512 benchmark constraint

def compute_metrics(pred):
    labels = pred.label_ids
    preds = pred.predictions.argmax(-1)
    precision, recall, f1, _ = precision_recall_fscore_support(labels, preds, average='binary')
    acc = accuracy_score(labels, preds)
    return {
        'accuracy': acc,
        'f1': f1,
        'precision': precision,
        'recall': recall
    }

def finetune_encoder():
    print(f"Initializing NEXT-GEN {MODEL_ID} for Sequence Classification...")
    
    # 1. Load Tokenizer
    tokenizer = AutoTokenizer.from_pretrained(MODEL_ID, trust_remote_code=True)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
        
    # 2. Load Model (Classification Head)
    print(f"Loading native precision weights for {MODEL_ID} (num_labels=2)...")
    start_time = time.time()
    
    model = AutoModelForSequenceClassification.from_pretrained(
        MODEL_ID,
        num_labels=2,
        ignore_mismatched_sizes=True,
        trust_remote_code=True
    )
    if model.config.pad_token_id is None:
        model.config.pad_token_id = tokenizer.pad_token_id
        
    print(f"Model loaded in {time.time() - start_time:.2f}s")

    # 3. Load & Preprocess Datasets
    print("Loading datasets...")
    train_df = pd.read_csv("datasets/final/train.csv")
    eval_df = pd.read_csv("datasets/final/test_turkish.csv") 
    
    train_dataset = Dataset.from_pandas(train_df)
    eval_dataset = Dataset.from_pandas(eval_df)
    
    def tokenize_function(examples):
        return tokenizer(examples["text"], padding="max_length", truncation=True, max_length=MAX_SEQ_LENGTH)
        
    print("Tokenizing datasets...")
    tokenized_train = train_dataset.map(tokenize_function, batched=True)
    tokenized_eval = eval_dataset.map(tokenize_function, batched=True)
    
    # Format for PyTorch
    tokenized_train = tokenized_train.remove_columns(["text"])
    tokenized_train = tokenized_train.rename_column("label", "labels")
    tokenized_train.set_format("torch")
    
    tokenized_eval = tokenized_eval.remove_columns(["text"])
    tokenized_eval = tokenized_eval.rename_column("label", "labels")
    tokenized_eval.set_format("torch")

    # 4. Initialize Trainer
    print("Initializing Trainer for ModernBERT-Large setup (1 Epoch Alignment)...")
    training_args = TrainingArguments(
        output_dir=os.path.join(OUTPUT_DIR, "checkpoints"),
        learning_rate=2e-5, # Standard classification LR
        per_device_train_batch_size=2, # Massively reduced to prevent Shared Memory swap (Out of VRAM)
        gradient_accumulation_steps=16, # 2 * 16 = 32 Effective Batch Size (Remains Mathematically Equal)
        per_device_eval_batch_size=8,
        num_train_epochs=1, # Matched to 1 Epoch
        weight_decay=0.01,
        eval_strategy="epoch",
        save_strategy="epoch",
        load_best_model_at_end=True,
        metric_for_best_model="f1",
        seed=3407,
        fp16=False, # Stable validation constraint
        bf16=False
    )

    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=tokenized_train,
        eval_dataset=tokenized_eval,
        processing_class=tokenizer, 
        compute_metrics=compute_metrics,
    )

    # 5. Execute Training
    print(f"Starting extraordinarily stable training for {MODEL_ID}...")
    trainer.train()
    
    # 6. Save Final Model
    print(f"Saving safely fine-tuned model to {OUTPUT_DIR}...")
    trainer.save_model(OUTPUT_DIR) 
    tokenizer.save_pretrained(OUTPUT_DIR)
    print("Training complete. ModernBERT-Large saved flawlessly.")

if __name__ == "__main__":
    finetune_encoder()

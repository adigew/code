import os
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
MODEL_ID = "dbmdz/distilbert-base-turkish-cased"
OUTPUT_DIR = "models_v3/encoder_only/fine_tune/distilbert_turkish"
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

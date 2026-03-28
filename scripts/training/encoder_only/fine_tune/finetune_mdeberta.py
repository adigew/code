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
MODEL_ID = "microsoft/mdeberta-v3-base"
OUTPUT_DIR = "models_v3/encoder_only/fine_tune/mdeberta"
MAX_SEQ_LENGTH = 512 # Standard limit for DeBERTa architectures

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
    print(f"Initializing {MODEL_ID} for Sequence Classification...")
    
    # 1. Load Tokenizer (DeBERTa v3 requires sentencepiece)
    # trust_remote_code=True is sometimes needed due to custom tokenizers in some older HF packages, but default is fine here.
    tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)
    
    # 2. Load Model (Classification Head)
    print(f"Loading native precision weights for {MODEL_ID} (num_labels=2)...")
    start_time = time.time()
    
    # Encoders are small enough to be trained in native precision without quantization
    model = AutoModelForSequenceClassification.from_pretrained(
        MODEL_ID,
        num_labels=2,
        ignore_mismatched_sizes=True
    )
    print(f"Model loaded in {time.time() - start_time:.2f}s")

    # 3. Load & Preprocess Datasets
    print("Loading datasets...")
    train_df = pd.read_csv("datasets/final/train.csv")
    eval_df = pd.read_csv("datasets/final/test_turkish.csv") # Used for on-the-fly validation
    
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
    print("Initializing Trainer for mDeBERTa-v3 setup (1 Epoch Alignment)...")
    training_args = TrainingArguments(
        output_dir=os.path.join(OUTPUT_DIR, "checkpoints"),
        learning_rate=2e-5, # Standard fine-tuning LR for Encoder
        per_device_train_batch_size=16, 
        gradient_accumulation_steps=2, # 16 * 2 = 32 Effective Batch Size (Matches Generative Models)
        per_device_eval_batch_size=16,
        num_train_epochs=1, # Matched to 1 Epoch for fair generative comparison
        weight_decay=0.01,
        warmup_ratio=0.1, # CRITICAL FOR DeBERTa: Prevents NaN gradient explosion at initial steps
        eval_strategy="epoch",
        save_strategy="epoch",
        load_best_model_at_end=True,
        metric_for_best_model="f1",
        seed=3407,
        fp16=False, # mDeBERTa mathematically crashes in FP16 mixed precision. Enforcing FP32 natively.
        bf16=False,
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
    print("Starting native Full Fine-Tuning...")
    trainer.train()
    
    # 6. Save Final Model
    print(f"Saving fully fine-tuned model to {OUTPUT_DIR}...")
    trainer.save_model(OUTPUT_DIR) # Automatically saves the head as well
    tokenizer.save_pretrained(OUTPUT_DIR)
    print("Training complete. Encoder model saved successfully.")

if __name__ == "__main__":
    finetune_encoder()


import os
import time
import torch
import pandas as pd
from datasets import Dataset
from transformers import (
    AutoModelForCausalLM,
    AutoTokenizer,
    BitsAndBytesConfig,
    TrainingArguments,
)
from peft import LoraConfig, AutoPeftModelForCausalLM
from trl import SFTTrainer
import requests
from huggingface_hub import configure_http_backend
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
from tqdm import tqdm

# --- SSL Configuration ---
def backend_factory() -> requests.Session:
    session = requests.Session()
    session.verify = False 
    return session

configure_http_backend(backend_factory=backend_factory)

# --- Script Configuration ---
# Using Gemma 2 2B Instruct (Fallback from Gemma 3)
BASE_MODEL_ID = "google/gemma-2-2b-it" 
DATA_PATH = "datasets/final/meajor_clean.csv"
OUTPUT_DIR = "models_v3/gemma-2-2b-phishing-detector-qlora"
RESULTS_FILE = "reports/pilot_results_analysis.txt"

def load_and_split_data(sample_size=None, test_size=0.1):
    """
    Loads merged data.
    Ensures Turkish data is represented.
    """
    print(f"Loading data from {DATA_PATH}...")
    try:
        df = pd.read_csv(DATA_PATH, low_memory=False)
    except FileNotFoundError:
        print(f"Error: File not found at {DATA_PATH}.")
        return None, None
        
    df['subject'] = df['subject'].fillna('')
    df['body'] = df['body'].fillna('')
    df['full_text'] = df['subject'] + " " + df['body']
    
    # Ensure label is int
    df = df.dropna(subset=['label'])
    df['label'] = df['label'].astype(int)
    
    # Shuffle
    df = df.sample(frac=1, random_state=42).reset_index(drop=True)
    
    if sample_size:
        print(f"Sampling dataset down to {sample_size} records.")
        # Try to keep Turkish proportion if possible, or just random
        # Let's just random sample for now, usually enough given the size
        df = df.head(sample_size)
        
    print(f"Total dataset size for training/eval: {len(df)}")
    print(f"Language distribution:\n{df['language'].value_counts().head()}")

    # Split
    # Stratify by label to ensure balance
    train_df, eval_df = train_test_split(df, test_size=test_size, random_state=42, stratify=df['label'])
    
    # Create Hugging Face Datasets
    # We keep 'language' in the dataset for evaluation filtering
    train_dataset = Dataset.from_pandas(train_df)
    eval_dataset = Dataset.from_pandas(eval_df)
    
    return train_dataset, eval_dataset

def format_chat_template(example):
    """
    Formats instruction for Gemma 3.
    Gemma uses <start_of_turn>user\n...<end_of_turn>\n<start_of_turn>model\n...
    But trl/tokenizer might handle this if we use apply_chat_template.
    For simplicity in SFTTrainer, we can construct the text manually if we know the token format,
    OR we can just use a standard prompt format and let the model learn it, 
    BUT for Instruct models, sticking to their template is best.
    
    Gemma Chat Template:
    <start_of_turn>user
    {content}<end_of_turn>
    <start_of_turn>model
    {response}<end_of_turn>
    """
    system_prompt = "You are a phishing detection expert. Classify the following email content as either 'Phishing' or 'Legitimate'."
    email_content = example['full_text']
    label_value = example['label']
    label = "Phishing" if label_value == 1 else "Legitimate"
    
    # Gemma Instruct Format
    prompt = (
        f"<start_of_turn>user\n"
        f"{system_prompt}\n\n"
        f"Email Content:\n{email_content}<end_of_turn>\n"
        f"<start_of_turn>model\n"
        f"Classification: {label}<end_of_turn>"
    )
    return prompt

def run_classification_evaluation(model, eval_dataset, tokenizer, desc="Evaluating", subset_lang=None, num_samples=None):
    """
    Evaluates the model. 
    If subset_lang is provided (e.g., 'tr'), filters the dataset for that language.
    """
    model.eval()
    
    if subset_lang:
        print(f"Filtering evaluation for language: {subset_lang}")
        # Filter logic
        # dataset.filter returns a new dataset
        eval_subset = eval_dataset.filter(lambda x: x['language'] == subset_lang)
        print(f"Samples found for {subset_lang}: {len(eval_subset)}")
        if len(eval_subset) == 0:
            print(f"No samples found for {subset_lang}. Skipping.")
            return {}
    else:
        eval_subset = eval_dataset
        
    if num_samples and len(eval_subset) > num_samples:
        eval_subset = eval_subset.select(range(num_samples))
        
    true_labels = []
    predicted_labels = []
    
    for example in tqdm(eval_subset, desc=desc):
        email_content = example['full_text']
        true_label = example['label']

        system_prompt = "You are a phishing detection expert. Classify the following email content as either 'Phishing' or 'Legitimate'."
        
        # Inference Prompt (No label)
        prompt = (
            f"<start_of_turn>user\n"
            f"{system_prompt}\n\n"
            f"Email Content:\n{email_content}<end_of_turn>\n"
            f"<start_of_turn>model\n"
            f"Classification:"
        )

        inputs = tokenizer(prompt, return_tensors="pt", truncation=True, max_length=2048).to(model.device)

        with torch.no_grad():
            outputs = model.generate(
                **inputs,
                max_new_tokens=10,
                pad_token_id=tokenizer.eos_token_id,
                do_sample=False
            )
        
        # Decode only the new tokens
        decoded_output = tokenizer.decode(outputs[0][inputs.input_ids.shape[1]:], skip_special_tokens=True).strip().lower()
        
        pred = -1
        if "phishing" in decoded_output:
            pred = 1
        elif "legitimate" in decoded_output:
            pred = 0
        
        if pred != -1:
            true_labels.append(true_label)
            predicted_labels.append(pred)
            
    if not predicted_labels:
        return {}
        
    metrics = {
        "Accuracy": accuracy_score(true_labels, predicted_labels),
        "Precision": precision_score(true_labels, predicted_labels, zero_division=0),
        "Recall": recall_score(true_labels, predicted_labels, zero_division=0),
        "F1-Score": f1_score(true_labels, predicted_labels, zero_division=0),
        "Count": len(predicted_labels)
    }
    
    print(f"Results for {desc}: {metrics}")
    return metrics

def fine_tune_gemma(sample_size=5000):
    print(f"\n{'='*40}")
    print(f"Starting GEMMA 3 Fine-Tuning & Eval")
    print(f"{'='*40}\n")
    
    # 1. Load Data
    train_dataset, eval_dataset = load_and_split_data(sample_size=sample_size)
    if not train_dataset: return

    # 2. Config
    quant_config = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_compute_dtype=torch.bfloat16
    )
    
    print(f"Loading base model: {BASE_MODEL_ID}")
    tokenizer = AutoTokenizer.from_pretrained(BASE_MODEL_ID)
    tokenizer.padding_side = "right" # Gemma usually right padding for generation
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
        
    base_model = AutoModelForCausalLM.from_pretrained(
        BASE_MODEL_ID,
        quantization_config=quant_config,
        device_map="auto"
    )
    
    print(f"Tokenizer vocab size: {len(tokenizer)}")
    print(f"Model vocab size: {base_model.config.vocab_size}")
    
    # Resize if needed
    if len(tokenizer) > base_model.config.vocab_size:
        print("Resizing model embeddings to match tokenizer...")
        base_model.resize_token_embeddings(len(tokenizer))
    
    # --- TURKISH BASELINE EVAL ---
    print("\n>>> Phase 1: Evaluating BASE MODEL (Turkish Only) <<<")
    base_tr_metrics = run_classification_evaluation(
        base_model, eval_dataset, tokenizer, 
        desc="Base Model (TR)", subset_lang='tr', num_samples=50
    )
    
    # 3. LoRA
    lora_config = LoraConfig(
        r=16,
        lora_alpha=32,
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
        lora_dropout=0.05,
        bias="none",
        task_type="CAUSAL_LM"
    )
    
    # 4. Training Args
    training_args = TrainingArguments(
        output_dir=OUTPUT_DIR,
        num_train_epochs=1,
        per_device_train_batch_size=1,
        gradient_accumulation_steps=4,
        gradient_checkpointing=True, # Enable GC to save memory
        optim="paged_adamw_32bit",
        learning_rate=2e-4,
        logging_steps=25,
        save_strategy="no",
        fp16=False,
        bf16=True
    )
    
    # 5. Trainer
    trainer = SFTTrainer(
        model=base_model,
        train_dataset=train_dataset,
        eval_dataset=eval_dataset,
        peft_config=lora_config,
        formatting_func=format_chat_template,
        args=training_args
    )
    
    print("\n>>> Phase 2: Fine-Tuning <<<")
    start_time = time.time()
    trainer.train()
    duration = time.time() - start_time
    print(f"Training took {duration:.2f}s")
    
    # Save
    trainer.save_model(OUTPUT_DIR + "_sft")
    
    # --- TURKISH FINETUNED EVAL ---
    print("\n>>> Phase 3: Evaluating FINE-TUNED MODEL (Turkish Only) <<<")
    ft_tr_metrics = run_classification_evaluation(
        trainer.model, eval_dataset, tokenizer,
        desc="Fine-Tuned (TR)", subset_lang='tr', num_samples=50
    )
    
    # Save and Print Results
    append_results(base_tr_metrics, ft_tr_metrics, duration)

def append_results(base_metrics, ft_metrics, duration):
    with open(RESULTS_FILE, "a") as f:
        f.write(f"\n\n{'='*50}\n")
        f.write(f"GEMMA 3 4B TURKISH EVALUATION REPORT\n")
        f.write(f"Date: {time.ctime()}\n")
        f.write(f"Training Duration: {duration:.2f}s\n")
        f.write(f"{'='*50}\n")
        
        f.write(f"{'Metric':<15} | {'Base (TR)':<15} | {'Fine-Tuned (TR)':<15} | {'Delta':<15}\n")
        f.write("-" * 65 + "\n")
        
        for k in ['Accuracy', 'F1-Score', 'Precision', 'Recall']:
            b_val = base_metrics.get(k, 0)
            f_val = ft_metrics.get(k, 0)
            d_val = f_val - b_val
            f.write(f"{k:<15} | {b_val:.4f}          | {f_val:.4f}          | {d_val:+.4f}\n")
            print(f"{k:<15} | {b_val:.4f}          | {f_val:.4f}          | {d_val:+.4f}")
            
    print(f"\nResults appended to {RESULTS_FILE}")

if __name__ == "__main__":
    fine_tune_gemma(sample_size=5000)

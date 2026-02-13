
import os
import torch
import pandas as pd
from datasets import Dataset
from transformers import (
    AutoModelForCausalLM,
    AutoTokenizer,
    BitsAndBytesConfig,
)
from peft import PeftModel
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix
from tqdm import tqdm
import seaborn as sns
import matplotlib.pyplot as plt

# --- CONFIGURATION ---
BASE_MODEL_ID = "Qwen/Qwen2.5-3B-Instruct"
DATA_PATH = "datasets/final/meajor_clean.csv"
ADAPTER_MODEL_PATH = "models_v3/qwen2.5-3b-phishing-detector-qlora_medium"

def load_and_split_data(sample_size=None, test_size=0.1):
    """
    Loads clean merged data from DATA_PATH.
    MUST USE SAME SETTINGS AS TRAINING to ensure separate test set.
    """
    print(f"Loading data from {DATA_PATH}...")
    try:
        df = pd.read_csv(DATA_PATH, low_memory=False)
    except FileNotFoundError:
        print(f"Error: File not found at {DATA_PATH}.")
        return None
        
    df['subject'] = df['subject'].fillna('')
    df['body'] = df['body'].fillna('')
    df['full_text'] = df['subject'] + " " + df['body']
    
    df['label'] = pd.to_numeric(df['label'], errors='coerce')
    df.dropna(subset=['label'], inplace=True)
    df['label'] = df['label'].astype(int)
    
    # Shuffle
    df = df.sample(frac=1, random_state=42).reset_index(drop=True)
    
    # Sample Down (MATCHING TRAINING LOGIC)
    if sample_size:
        print(f"Sampling dataset down to {sample_size} records (same as training).")
        df = df.head(sample_size)

    # Split (MATCHING TRAINING LOGIC)
    train_df, eval_df = train_test_split(df, test_size=test_size, random_state=42, stratify=df['label'])
    
    print(f"Evaluation Set Size: {len(eval_df)}")
    return Dataset.from_pandas(eval_df)

def evaluate_model():
    print(f"{'='*40}")
    print(f"EVALUATING SAVED MODEL")
    print(f"Adapter Path: {ADAPTER_MODEL_PATH}")
    print(f"{'='*40}\n")

    # 1. Load Dataset (Eval Only)
    # We used 5000 samples for the medium run
    eval_dataset = load_and_split_data(sample_size=5000, test_size=0.1) 
    
    # 2. Load Tokenizer & Base Model
    print("Loading base model...")
    quantization_config = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_compute_dtype=torch.bfloat16
    )
    tokenizer = AutoTokenizer.from_pretrained(BASE_MODEL_ID, trust_remote_code=True)
    tokenizer.pad_token = tokenizer.eos_token if tokenizer.eos_token else "<|endoftext|>"
    
    base_model = AutoModelForCausalLM.from_pretrained(
        BASE_MODEL_ID,
        quantization_config=quantization_config,
        device_map="auto",
        trust_remote_code=True
    )

    # 3. Load LoRA Adapters
    print("Loading LoRA adapters...")
    model = PeftModel.from_pretrained(base_model, ADAPTER_MODEL_PATH)
    model.eval()

    # 4. Run Evaluation
    true_labels = []
    predicted_labels = []
    
    print(f"\nRunning evaluation on all {len(eval_dataset)} samples...")
    
    for example in tqdm(eval_dataset):
        email_content = example['full_text']
        true_labels.append(example['label'])
        
        system_prompt = "You are a phishing detection expert. Classify the following email content as either 'Phishing' or 'Legitimate'."
        prompt = (
            f"<|im_start|>system\n{system_prompt}<|im_end|>\n"
            f"<|im_start|>user\nEmail Content:\n{email_content}<|im_end|>\n"
            f"<|im_start|>assistant\nClassification:"
        )
        
        inputs = tokenizer(prompt, return_tensors="pt", truncation=True, max_length=2048).to(model.device)
        
        with torch.no_grad():
            outputs = model.generate(
                **inputs,
                max_new_tokens=10,
                pad_token_id=tokenizer.eos_token_id,
                do_sample=False
            )
            
        decoded_output = tokenizer.decode(outputs[0][inputs.input_ids.shape[1]:], skip_special_tokens=True).strip().lower()
        
        if "phishing" in decoded_output:
            predicted_labels.append(1)
        elif "legitimate" in decoded_output:
            predicted_labels.append(0)
        else:
            # Fallback for ambiguous output (rare with fine-tuning but robust to handle)
            predicted_labels.append(0) 

    # 5. Metrics
    acc = accuracy_score(true_labels, predicted_labels)
    prec = precision_score(true_labels, predicted_labels, zero_division=0)
    rec = recall_score(true_labels, predicted_labels, zero_division=0)
    f1 = f1_score(true_labels, predicted_labels, zero_division=0)
    cm = confusion_matrix(true_labels, predicted_labels)

    print(f"\n{'='*40}")
    print(f"FINAL RESULTS (N={len(eval_dataset)})")
    print(f"{'='*40}")
    print(f"Accuracy:  {acc:.4f}")
    print(f"Precision: {prec:.4f}")
    print(f"Recall:    {rec:.4f}")
    print(f"F1-Score:  {f1:.4f}")
    print(f"{'='*40}")
    print(f"Confusion Matrix:\n{cm}")
    
    # Save results to file
    with open("final_evaluation_results.txt", "w") as f:
        f.write("FINAL EVALUATION RESULTS (Medium Scale Model)\n")
        f.write("=============================================\n")
        f.write(f"Sample Size: {len(eval_dataset)}\n")
        f.write(f"Accuracy:  {acc:.4f}\n")
        f.write(f"Precision: {prec:.4f}\n")
        f.write(f"Recall:    {rec:.4f}\n")
        f.write(f"F1-Score:  {f1:.4f}\n")
        f.write(f"\nConfusion Matrix:\n{cm}\n")

if __name__ == "__main__":
    evaluate_model()

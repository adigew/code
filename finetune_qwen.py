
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
# Updated to Qwen 2.5 3B Instruct
BASE_MODEL_ID = "Qwen/Qwen2.5-3B-Instruct" 
REAL_DATA_PATH = "meajor_preprocessed.csv"
SYNTHETIC_DATA_PATH = "synthetic_phishing_data_tr.csv"
OUTPUT_DIR = "models_v3/qwen2.5-3b-phishing-detector-qlora"

def load_and_split_data(sample_size=None, test_size=0.2):
    """
    Loads real and optionally synthetic data, combines them, splits into train/eval sets,
    and returns them as Hugging Face Datasets.
    Uses meajor_preprocessed.csv as agreed.
    """
    # Load real data
    print(f"Loading real data from {REAL_DATA_PATH}...")
    try:
        df_real = pd.read_csv(REAL_DATA_PATH, low_memory=False)
        if 'Unnamed: 0' in df_real.columns:
            df_real = df_real.drop(columns=['Unnamed: 0'])
            
        df_real['subject'] = df_real['subject'].fillna('')
        df_real['body'] = df_real['body'].fillna('')
        # Combine Subject + Body for rich context
        df_real['full_text'] = df_real['subject'] + " " + df_real['body']
        
        df_real['label'] = pd.to_numeric(df_real['label'], errors='coerce')
        df_real.dropna(subset=['label'], inplace=True)
        df_real['label'] = df_real['label'].astype(int)

        qwen_data_real = df_real[['full_text', 'label']]
        print(f"Loaded {len(qwen_data_real)} real data samples.")
    except FileNotFoundError:
        print(f"Error: Real data file not found at {REAL_DATA_PATH}. Aborting.")
        return None, None
    except Exception as e:
        print(f"Error loading real data: {e}")
        return None, None

    # Load synthetic data
    combined_data = qwen_data_real
    if os.path.exists(SYNTHETIC_DATA_PATH):
        print(f"Loading synthetic data from {SYNTHETIC_DATA_PATH}...")
        try:
            qwen_data_synthetic = pd.read_csv(SYNTHETIC_DATA_PATH)
            qwen_data_synthetic = qwen_data_synthetic[['full_text', 'label']]
            print(f"Loaded {len(qwen_data_synthetic)} synthetic data samples.")
            combined_data = pd.concat([combined_data, qwen_data_synthetic], ignore_index=True)
        except Exception as e:
            print(f"Warning: Could not load or process synthetic data: {e}")
    
    # Shuffle the dataset
    combined_data = combined_data.sample(frac=1, random_state=42).reset_index(drop=True)
    
    if sample_size:
        print(f"Sampling dataset down to {sample_size} records.")
        combined_data = combined_data.head(sample_size)

    print(f"Total combined dataset size: {len(combined_data)}")

    # Split data into training and evaluation sets
    train_df, eval_df = train_test_split(combined_data, test_size=test_size, random_state=42, stratify=combined_data['label'])
    
    # Convert pandas DataFrames to Hugging Face Datasets
    train_dataset = Dataset.from_pandas(train_df)
    eval_dataset = Dataset.from_pandas(eval_df)
    
    return train_dataset, eval_dataset

def format_chat_template(example):
    """
    Formats the instruction using Qwen's chat template structure (ChatML).
    """
    system_prompt = "You are a phishing detection expert. Classify the following email content as either 'Phishing' or 'Legitimate'."
    email_content = example['full_text']
    label_value = example['label']
    label = "Phishing" if label_value == 1 else "Legitimate"
    
    # Qwen/ChatML format
    # <|im_start|>system\n{system}<|im_end|>\n<|im_start|>user\n{user}<|im_end|>\n<|im_start|>assistant\n{assistant}<|im_end|>
    
    prompt = (
        f"<|im_start|>system\n{system_prompt}<|im_end|>\n"
        f"<|im_start|>user\nEmail Content:\n{email_content}<|im_end|>\n"
        f"<|im_start|>assistant\nClassification: {label}<|im_end|>"
    )
    return prompt


def fine_tune_qwen(sample_size=5000):
    """
    The main function to perform QLoRA fine-tuning and comparative evaluation.
    Includes logic to estimate full training time.
    """
    print(f"\n{'='*40}")
    print(f"Starting MEDIUM-SCALE STUDY with {sample_size} samples")
    print(f"{'='*40}\n")

    # 1. Load and split the dataset
    train_dataset, eval_dataset = load_and_split_data(sample_size=sample_size, test_size=0.1)
    if train_dataset is None:
        return

    # 2. Configure Quantization
    quantization_config = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_compute_dtype=torch.bfloat16
    )

    # 3. Load Tokenizer and Base Model
    print(f"Loading base model: {BASE_MODEL_ID}")
    tokenizer = AutoTokenizer.from_pretrained(BASE_MODEL_ID, trust_remote_code=True)
    tokenizer.pad_token = tokenizer.eos_token if tokenizer.eos_token else "<|endoftext|>"
    tokenizer.padding_side = "right"

    base_model = AutoModelForCausalLM.from_pretrained(
        BASE_MODEL_ID,
        quantization_config=quantization_config,
        device_map="auto",
        trust_remote_code=True
    )

    # --- BASELINE EVALUATION (Fast) ---
    print("\n>>> Phase 1: Evaluating BASE MODEL (Zero-shot) - Subset <<<")
    # Limit to 50 samples to keep it under 2-3 minutes
    base_metrics = run_classification_evaluation(base_model, eval_dataset, tokenizer, desc="Evaluating Base Model", num_samples=50)

    # 4. Configure LoRA
    lora_config = LoraConfig(
        r=16, 
        lora_alpha=32, 
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
        lora_dropout=0.05,
        bias="none",
        task_type="CAUSAL_LM"
    )

    # 5. Configure Training Arguments
    training_args = TrainingArguments(
        output_dir=OUTPUT_DIR,
        num_train_epochs=1,
        per_device_train_batch_size=1, 
        per_device_eval_batch_size=1,
        gradient_accumulation_steps=4,
        optim="paged_adamw_32bit",
        learning_rate=2e-4,
        lr_scheduler_type="cosine",
        logging_steps=25, 
        save_strategy="no", 
        fp16=False,
        bf16=True,
    )

    # 6. Initialize the Trainer
    trainer = SFTTrainer(
        model=base_model, 
        train_dataset=train_dataset,
        eval_dataset=eval_dataset,
        peft_config=lora_config,
        formatting_func=format_chat_template,
        args=training_args,
    )

    # 7. Start Fine-Tuning with Timing
    print("\n>>> Phase 2: Starting FINE-TUNING <<<")
    start_time = time.time()
    
    trainer.train()
    
    end_time = time.time()
    duration = end_time - start_time
    print(f"Fine-tuning complete in {duration:.2f} seconds ({duration/60:.2f} minutes).")

    # --- TIME ESTIMATION ---
    train_samples = len(train_dataset)
    time_per_sample = duration / train_samples
    full_dataset_size = 146808  # From our analysis
    # Assume 90% train split for full run
    full_train_size = int(full_dataset_size * 0.9)
    estimated_full_time_seconds = full_train_size * time_per_sample
    estimated_full_time_hours = estimated_full_time_seconds / 3600
    
    print(f"\n{'='*40}")
    print(f"TIME ESTIMATION FOR FULL DATASET")
    print(f"{'='*40}")
    print(f"Training Samples: {train_samples}")
    print(f"Time Taken: {duration:.2f}s")
    print(f"Time Per Sample: {time_per_sample:.4f}s")
    print("-" * 40)
    print(f"Full Dataset Size: {full_dataset_size}")
    print(f"Est. Training Set (90%): {full_train_size}")
    print(f"ESTIMATED FULL TIME: {estimated_full_time_hours:.2f} HOURS")
    print(f"{'='*40}\n")

    # 8. Save the best LoRA Adapters
    pilot_dir = OUTPUT_DIR + "_medium"
    print(f"Saving medium-scale model to {pilot_dir}")
    trainer.save_model(pilot_dir)
    
    # 9. Perform Evaluation on Fine-Tuned Model
    print("\n>>> Phase 3: Evaluating FINE-TUNED MODEL (Subset) <<<")
    ft_metrics = run_classification_evaluation(trainer.model, eval_dataset, tokenizer, desc="Evaluating Fine-Tuned Model", num_samples=50)

    # 10. Comparative Results
    print(f"\n{'='*40}")
    print("MEDIUM-SCALE STUDY RESULTS COMPARISON")
    print(f"{'='*40}")
    print(f"{'Metric':<15} | {'Base Model':<15} | {'Fine-Tuned':<15} | {'Improvement':<15}")
    print("-" * 65)
    for key in base_metrics:
        base_val = base_metrics[key]
        ft_val = ft_metrics.get(key, 0)
        diff = ft_val - base_val
        print(f"{key:<15} | {base_val:.4f}          | {ft_val:.4f}          | {diff:+.4f}")
    print("-" * 65)

def run_classification_evaluation(model, eval_dataset, tokenizer, desc="Evaluating", num_samples=None):
    """
    Uses the model to run a classification evaluation. Returns a dict of metrics.
    """
    model.eval()
    true_labels = []
    predicted_labels = []
    
    # Evaluate on a subset for speed
    if num_samples and len(eval_dataset) > num_samples:
        print(f"Subsampling evaluation to {num_samples} samples for speed...")
        eval_subset = eval_dataset.select(range(num_samples))
    else:
        eval_subset = eval_dataset
    
    for example in tqdm(eval_subset, desc=desc):
        email_content = example['full_text']
        true_label = example['label']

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
        
        pred = -1
        if "phishing" in decoded_output:
            pred = 1
        elif "legitimate" in decoded_output:
            pred = 0
        
        if pred != -1:
            true_labels.append(true_label)
            predicted_labels.append(pred)

    if not predicted_labels:
        print("Could not parse any predictions.")
        return {}
        
    metrics = {
        "Accuracy": accuracy_score(true_labels, predicted_labels),
        "Precision": precision_score(true_labels, predicted_labels, zero_division=0),
        "Recall": recall_score(true_labels, predicted_labels, zero_division=0),
        "F1-Score": f1_score(true_labels, predicted_labels, zero_division=0)
    }
    
    print(f"Results for {desc}: {metrics}")
    return metrics

if __name__ == "__main__":
    fine_tune_qwen(sample_size=5000) # Medium sample

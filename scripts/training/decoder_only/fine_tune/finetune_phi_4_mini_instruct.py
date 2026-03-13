import os
import time
os.environ["HF_HUB_DISABLE_SSL_VERIFY"] = "1"
import torch
import pandas as pd
from datasets import Dataset
from trl import SFTTrainer, SFTConfig
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
from peft import LoraConfig, get_peft_model

# --- Configuration Constants ---
MODEL_ID = "microsoft/Phi-4-mini-instruct"
OUTPUT_DIR = "models_v3/decoder_only/fine_tune/phi_4_mini_instruct_lora"
MAX_SEQ_LENGTH = 768

def formatting_prompts_func(examples):
    texts = examples["text"]
    labels = examples["label"]
    formatted_texts = []
    for text, label in zip(texts, labels):
        prompt = f"""Analyze the following email and determine if it is Phishing (1) or Legitimate (0).\nProvide ONLY the number 1 or 0 as your response.\n\nEmail:\n{text}\n\nPrediction: {label}"""
        formatted_texts.append(prompt)
    return {"formatted_text": formatted_texts}

def finetune_model():
    print(f"Initializing {MODEL_ID} (Transformer Optimized Path - Windows)...")
    
    # 1. Load Tokenizer
    tokenizer = AutoTokenizer.from_pretrained(MODEL_ID, trust_remote_code=True)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    # 2. 4-Bit Quantization Config
    bnb_config = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_use_double_quant=True,
        bnb_4bit_compute_dtype=torch.bfloat16
    )

    # 3. Load Model
    print(f"Loading weights for {MODEL_ID} (3.8B Parameters)...")
    start_time = time.time()
    model = AutoModelForCausalLM.from_pretrained(
        MODEL_ID,
        quantization_config=bnb_config,
        device_map="auto",
        trust_remote_code=True
    )
    print(f"Model weights loaded in {time.time() - start_time:.2f}s")
    model.gradient_checkpointing_enable()

    # 4. LoRA Config
    print("Applying LoRA adapters...")
    lora_config = LoraConfig(
        r=16,
        lora_alpha=16,
        # Phi-4 modules (check specific module names if needed, usually same as Llama/Phi-3)
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
        lora_dropout=0.05,
        bias="none",
        task_type="CAUSAL_LM"
    )
    model = get_peft_model(model, lora_config)
    print("LoRA adapters applied successfully.")

    # 5. Load and Process Dataset
    print("Loading full dataset...")
    train_df = pd.read_csv("datasets/final/train.csv")
    dataset = Dataset.from_pandas(train_df)
    
    print(f"Applying fast batched formatting to {len(dataset)} samples...")
    train_dataset = dataset.map(
        formatting_prompts_func,
        batched=True,
        batch_size=2000,
        remove_columns=dataset.column_names
    )
    print("Dataset ready.")

    # 6. Initialize Trainer
    print("Initializing SFTTrainer...")
    trainer = SFTTrainer(
        model=model,
        train_dataset=train_dataset,
        processing_class=tokenizer,
        args=SFTConfig(
            dataset_text_field="formatted_text",
            max_length=MAX_SEQ_LENGTH,
            per_device_train_batch_size=1, # Reduced for 3.8B model
            gradient_accumulation_steps=32, # Increased to maintain effective batch size
            warmup_steps=100,
            num_train_epochs=1,
            learning_rate=2e-4,
            bf16=True, 
            logging_steps=50,
            optim="paged_adamw_8bit",
            weight_decay=0.01,
            lr_scheduler_type="linear",
            seed=3407,
            output_dir=os.path.join(OUTPUT_DIR, "checkpoints"),
            save_strategy="steps",
            save_steps=1000,
            save_total_limit=2,
            remove_unused_columns=False,
            gradient_checkpointing=True,
        ),
    )
    print("Trainer initialized.")

    # 7. Execute Training (Est. 18-24 hours for 3.8B on 4090)
    print("Starting training (Approx. 18-24 hours for 3.8B model on Laptop 4090)...")
    trainer.train()
    
    # 8. Save Final Model and Adapters
    print(f"Saving model to {OUTPUT_DIR}...")
    model.save_pretrained(OUTPUT_DIR)
    tokenizer.save_pretrained(OUTPUT_DIR)
    print("Fine-tuning complete. Model saved successfully.")

if __name__ == "__main__":
    finetune_model()

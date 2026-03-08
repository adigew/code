import os
os.environ["HF_HUB_DISABLE_SSL_VERIFY"] = "1"
import torch
import pandas as pd
from datasets import Dataset
from trl import SFTTrainer, SFTConfig
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
from peft import LoraConfig, get_peft_model

# --- Configuration Constants ---
MODEL_ID = "ibm-granite/granite-4.0-h-350m"
OUTPUT_DIR = "models_v3/decoder_only/fine_tune/granite_4_0_h_350m_lora"
MAX_SEQ_LENGTH = 768

def formatting_prompts_func(examples, tokenizer):
    texts = examples["text"]
    labels = examples["label"]
    formatted_texts = []
    for text, label in zip(texts, labels):
        # Professional Phishing Instruction Prompt
        prompt = f"""Analyze the following email and determine if it is Phishing (1) or Legitimate (0).\nProvide ONLY the number 1 or 0 as your response.\n\nEmail:\n{text}\n\nPrediction: {label}"""
        if tokenizer.eos_token:
            prompt += tokenizer.eos_token
        formatted_texts.append(prompt)
    return {"formatted_prompt": formatted_texts}

def finetune_model():
    print(f"Initializing {MODEL_ID} (Hybrid Mamba-2 + Transformer)...")
    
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
    model = AutoModelForCausalLM.from_pretrained(
        MODEL_ID,
        quantization_config=bnb_config,
        device_map="auto",
        trust_remote_code=True
    )
    model.gradient_checkpointing_enable()

    # 4. LoRA Config
    # Targeting common linear layers in Granite-H
    lora_config = LoraConfig(
        r=16,
        lora_alpha=16,
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
        lora_dropout=0.05,
        bias="none",
        task_type="CAUSAL_LM"
    )
    model = get_peft_model(model, lora_config)

    # 5. Load and Format Dataset
    print("Loading dataset...")
    train_df = pd.read_csv("datasets/final/train.csv")
    train_dataset = Dataset.from_pandas(train_df).map(
        lambda x: formatting_prompts_func(x, tokenizer), 
        batched=True
    )

    # 6. Initialize Trainer
    trainer = SFTTrainer(
        model=model,
        train_dataset=train_dataset,
        processing_class=tokenizer,
        args=SFTConfig(
            dataset_text_field="formatted_prompt",
            max_length=MAX_SEQ_LENGTH,
            per_device_train_batch_size=2,
            gradient_accumulation_steps=16,
            warmup_steps=100,
            num_train_epochs=1,
            learning_rate=2e-4,
            bf16=True, # RTX 4090 support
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

    # 7. Execute Training
    print("Starting training (Hybrid Model Trial/Run)...")
    trainer.train()
    
    # 8. Save Final Model and Adapters
    print(f"Saving model to {OUTPUT_DIR}...")
    model.save_pretrained(OUTPUT_DIR)
    tokenizer.save_pretrained(OUTPUT_DIR)
    print("Fine-tuning complete.")

if __name__ == "__main__":
    finetune_model()

import os
os.environ["HF_HUB_DISABLE_SSL_VERIFY"] = "1"
import torch
import pandas as pd
from datasets import Dataset
from trl import SFTTrainer
from transformers import TrainingArguments, AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training

# --- Configuration Constants ---
MODEL_ID = "unsloth/gemma-3-270m-it"
USE_4BIT = False
OUTPUT_DIR = "models_v3/decoder_only/fine_tune/gemma_3_270m_it_lora"
MAX_SEQ_LENGTH = 768

def formatting_prompts_func(examples, tokenizer):
    texts = examples["text"]
    labels = examples["label"]
    formatted_texts = []
    for text, label in zip(texts, labels):
        prompt = f"""Analyze the following email and determine if it is Phishing (1) or Legitimate (0).\nProvide ONLY the number 1 or 0 as your response.\n\nEmail:\n{text}\n\nPrediction: {label}"""
        if tokenizer.eos_token:
            prompt += tokenizer.eos_token
        formatted_texts.append(prompt)
    return {"formatted_prompt": formatted_texts}

def finetune_model():
    print(f"Initializing {MODEL_ID}... (4-bit: True)")
    
    tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    bnb_config = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_use_double_quant=True,
        bnb_4bit_compute_dtype=torch.bfloat16
    )

    model = AutoModelForCausalLM.from_pretrained(
        MODEL_ID,
        quantization_config=bnb_config,
        device_map="auto"
    )
    model.gradient_checkpointing_enable()

    lora_config = LoraConfig(
        r=16,
        lora_alpha=16,
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
        lora_dropout=0.05,
        bias="none",
        task_type="CAUSAL_LM"
    )
    model = get_peft_model(model, lora_config)

    train_df = pd.read_csv("datasets/final/train.csv")
    train_dataset = Dataset.from_pandas(train_df).map(lambda x: formatting_prompts_func(x, tokenizer), batched=True)

    from trl import SFTConfig
    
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
            bf16=True,
            logging_steps=50,
            optim="paged_adamw_8bit",
            weight_decay=0.01,
            lr_scheduler_type="linear",
            seed=3407,
            output_dir=os.path.join(OUTPUT_DIR, "checkpoints"),
            save_strategy="steps",
            save_steps=500,
            save_total_limit=2,
            remove_unused_columns=False,
            gradient_checkpointing=True,
        ),
    )

    trainer.train()
    model.save_pretrained(OUTPUT_DIR)
    tokenizer.save_pretrained(OUTPUT_DIR)
    print("Fine-tuning complete.")

if __name__ == "__main__":
    finetune_model()

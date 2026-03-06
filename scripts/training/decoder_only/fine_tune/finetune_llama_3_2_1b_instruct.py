import os
os.environ["HF_HUB_DISABLE_SSL_VERIFY"] = "1"
import torch
import pandas as pd
from datasets import Dataset
from trl import SFTTrainer
from transformers import TrainingArguments
from unsloth import FastLanguageModel

# --- Configuration Constants ---
MODEL_ID = "unsloth/Llama-3.2-1B-Instruct-GGUF"
USE_4BIT = False
OUTPUT_DIR = "models_v3/decoder_only/fine_tune/llama_3_2_1b_instruct_lora"
MAX_SEQ_LENGTH = 2048

def formatting_prompts_func(examples):
    texts = examples["text"]
    labels = examples["label"]
    formatted_texts = []
    for text, label in zip(texts, labels):
        prompt = f"""Analyze the following email and determine if it is Phishing (1) or Legitimate (0).\nProvide ONLY the number 1 or 0 as your response.\n\nEmail:\n{text}\n\nPrediction: {label}"""
        prompt += FastLanguageModel.tokenizer._eos_token
        formatted_texts.append(prompt)
    return {"formatted_prompt": formatted_texts}

def finetune_model():
    print(f"Initializing {MODEL_ID} via Unsloth... (4-bit: {USE_4BIT})")
    model, tokenizer = FastLanguageModel.from_pretrained(
        model_name=MODEL_ID, max_seq_length=MAX_SEQ_LENGTH, dtype=torch.bfloat16, load_in_4bit=USE_4BIT
    )
    FastLanguageModel.tokenizer = tokenizer

    model = FastLanguageModel.get_peft_model(
        model, r=16, target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
        lora_alpha=16, lora_dropout=0, bias="none", use_gradient_checkpointing="unsloth", random_state=3407,
    )

    train_df = pd.read_csv("datasets/final/train.csv")
    val_df = pd.read_csv("datasets/final/val.csv")

    train_dataset = Dataset.from_pandas(train_df).map(formatting_prompts_func, batched=True)
    val_dataset = Dataset.from_pandas(val_df).map(formatting_prompts_func, batched=True)

    trainer = SFTTrainer(
        model=model, tokenizer=tokenizer, train_dataset=train_dataset, eval_dataset=val_dataset,
        dataset_text_field="formatted_prompt", max_seq_length=MAX_SEQ_LENGTH, dataset_num_proc=2, packing=False,
        args=TrainingArguments(
            per_device_train_batch_size=2, gradient_accumulation_steps=4, warmup_steps=100, num_train_epochs=3,
            eval_strategy="epoch", learning_rate=2e-4, fp16=False, bf16=True, logging_steps=50, optim="adamw_8bit",
            weight_decay=0.01, lr_scheduler_type="linear", seed=3407, output_dir=os.path.join(OUTPUT_DIR, "checkpoints"),
        ),
    )

    trainer.train()
    model.save_pretrained(OUTPUT_DIR)
    tokenizer.save_pretrained(OUTPUT_DIR)
    print("Fine-tuning complete.")

if __name__ == "__main__":
    finetune_model()

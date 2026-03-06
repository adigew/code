import os
os.environ['HF_HUB_DISABLE_SSL_VERIFY'] = '1'
import torch
import pandas as pd
from datasets import Dataset
from trl import SFTTrainer
from transformers import TrainingArguments
from unsloth import FastLanguageModel

# --- Configuration ---
MODEL_ID = "unsloth/gemma-3-270m-it" # Using the base 16-bit Unsloth model
TRAIN_DATA_PATH = "datasets/final/train.csv"
VAL_DATA_PATH = "datasets/final/val.csv"
OUTPUT_DIR = "models_v3/decoder_only/fine_tune/gemma_3_270m_lora"
MAX_SEQ_LENGTH = 2048

def formatting_prompts_func(examples):
    """
    Formats the prompt exactly as seen in the zero-shot step, but appends the correct label.
    """
    texts = examples["text"]
    labels = examples["label"]
    formatted_texts = []
    
    for text, label in zip(texts, labels):
        # We teach the model to output exactly the zero-shot format expected
        prompt = f"""Analyze the following email and determine if it is Phishing (1) or Legitimate (0).
Provide ONLY the number 1 or 0 as your response.

Email:
{text}

Prediction: {label}"""
        
        # Append EOS token to teach the model to stop generating
        prompt += FastLanguageModel.tokenizer._eos_token
        formatted_texts.append(prompt)
        
    return {"formatted_prompt": formatted_texts}

def main():
    print("Initializing Gemma 3 270M unquantized (16-bit) via Unsloth...")
    
    # 1. Load Model
    # NO 4-bit quantization because the model is < 1.5B parameters. 
    # We use full bfloat16 precision for the base weights.
    model, tokenizer = FastLanguageModel.from_pretrained(
        model_name=MODEL_ID,
        max_seq_length=MAX_SEQ_LENGTH,
        dtype=torch.bfloat16, 
        load_in_4bit=False, 
    )
    
    # Enable Unsloth's optimized EOS token mapping strategy
    FastLanguageModel.tokenizer = tokenizer

    # 2. Add LoRA Adapters
    # Even though we didn't quantize the base model, we MUST use LoRA.
    # Full fine-tuning would update 270 Million params, which is slow and memory intensive.
    # LoRA only updates ~1-2% of the parameters.
    print("Applying LoRA adapters...")
    model = FastLanguageModel.get_peft_model(
        model,
        r=16, 
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj",
                        "gate_proj", "up_proj", "down_proj",],
        lora_alpha=16,
        lora_dropout=0, 
        bias="none",    
        use_gradient_checkpointing="unsloth", # Crucial for Low-VRAM
        random_state=3407,
    )

    # 3. Load Dataset
    print(f"Loading datasets from {TRAIN_DATA_PATH} & {VAL_DATA_PATH}...")
    train_df = pd.read_csv(TRAIN_DATA_PATH)
    val_df = pd.read_csv(VAL_DATA_PATH)
    
    # For quick script testing, you can uncomment these (uncomment after proxy is fixed to verify pipeline):
    # train_df = train_df.head(1000)
    # val_df = val_df.head(100)

    train_dataset = Dataset.from_pandas(train_df)
    val_dataset = Dataset.from_pandas(val_df)
    
    # Format the dataset with our EOS token templates
    train_dataset = train_dataset.map(formatting_prompts_func, batched=True)
    val_dataset = val_dataset.map(formatting_prompts_func, batched=True)

    # 4. Configure Trainer
    print("Configuring SFTTrainer...")
    trainer = SFTTrainer(
        model=model,
        tokenizer=tokenizer,
        train_dataset=train_dataset,
        eval_dataset=val_dataset,
        dataset_text_field="formatted_prompt",
        max_seq_length=MAX_SEQ_LENGTH,
        dataset_num_proc=2,
        packing=False, # We don't pack instructions to keep contexts clean
        args=TrainingArguments(
            per_device_train_batch_size=2,
            gradient_accumulation_steps=4,
            warmup_steps=100,
            num_train_epochs=3, # Adjusted to 3-5 epochs layout
            eval_strategy="epoch", # Evaluate at the end of every epoch
            learning_rate=2e-4,
            fp16=False,
            bf16=True, # Modern standard for Ampere+ GPUs (RTX 3000/4000)
            logging_steps=50,
            optim="adamw_8bit",
            weight_decay=0.01,
            lr_scheduler_type="linear",
            seed=3407,
            output_dir="reports/evaluation/decoder_only/fine_tune/checkpoints",
        ),
    )

    # 5. Train
    print("Starting Fine-Tuning Process...")
    trainer_stats = trainer.train()
    
    print("\n--- Training Complete ---")
    print(f"Time Taken: {trainer_stats.metrics['train_runtime']:.2f} seconds")

    # 6. Save final LoRA adapters
    print(f"Saving final LoRA adapters to {OUTPUT_DIR}...")
    model.save_pretrained(OUTPUT_DIR) # Save LoRA weights locally
    tokenizer.save_pretrained(OUTPUT_DIR)
    
    print("Done! Model is ready for inference testing.")

if __name__ == "__main__":
    main()

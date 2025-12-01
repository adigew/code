import pandas as pd
from sklearn.model_selection import train_test_split
from datasets import Dataset
from transformers import AutoTokenizer, AutoModelForSequenceClassification, TrainingArguments, Trainer
from peft import LoraConfig, get_peft_model
import torch
import numpy as np
import evaluate
import os

# --- Configuration ---
INPUT_DATA_PATH = "meajor_cleaned.csv"
MODEL_OUTPUT_DIR = "models"
LLM_CHECKPOINT = "distilbert-base-uncased" # A lightweight transformer model
LLM_MODEL_NAME = "distilbert_phishing_lora"
FINAL_MODEL_PATH = os.path.join(MODEL_OUTPUT_DIR, LLM_MODEL_NAME)

# Ensure model output directory exists
os.makedirs(FINAL_MODEL_PATH, exist_ok=True)


# --- Main LLM Training Logic ---
def main():
    """
    Main function to orchestrate LLM fine-tuning with LoRA.
    """
    # Check for CUDA availability
    use_cuda = torch.cuda.is_available()
    if use_cuda:
        print("CUDA is available. Training will be on the GPU.")
    else:
        print("CUDA not available. Training will be on the CPU, which can be very slow.")
        
    # WARNING: Temporarily disabling SSL certificate verification for Hugging Face Hub downloads.
    # This is NOT recommended for production environments due to security implications.
    # It is used here as a workaround for persistent SSL errors during development.
    os.environ["HF_HUB_DISABLE_SSL_CERT_VERIFICATION"] = "1"
    
    print(f"Loading cleaned text data from: {INPUT_DATA_PATH}")

    try:
        df = pd.read_csv(INPUT_DATA_PATH)
        print("Cleaned data loaded successfully.")
    except FileNotFoundError:
        print(f"Error: Input file not found at {INPUT_DATA_PATH}. Please ensure the file exists.")
        return
    except Exception as e:
        print(f"An error occurred during file loading: {e}")
        return

    print(f"Dataset shape: {df.shape}")
    print("First 5 rows of cleaned data:")
    print(df.head())

    # Ensure 'label' column is integer type
    df['label'] = df['label'].astype(int)

    # Split data into training and validation sets
    print("\nSplitting data into training and validation sets...")
    train_df, val_df = train_test_split(df, test_size=0.2, random_state=42, stratify=df['label'])
    
    # Convert pandas DataFrames to Hugging Face Datasets
    train_dataset = Dataset.from_pandas(train_df, preserve_index=False)
    val_dataset = Dataset.from_pandas(val_df, preserve_index=False)
    
    print(f"Train dataset size: {len(train_dataset)}")
    print(f"Validation dataset size: {len(val_dataset)}")

    # Initialize tokenizer
    print(f"\nInitializing tokenizer for {LLM_CHECKPOINT}...")
    tokenizer = AutoTokenizer.from_pretrained(LLM_CHECKPOINT)

    # Tokenize the datasets
    def tokenize_function(examples):
        # Ensure all items in the "body" column are strings
        return tokenizer([str(x) for x in examples["body"]], truncation=True, padding="max_length", max_length=512)

    print("Tokenizing datasets...")
    tokenized_train_dataset = train_dataset.map(tokenize_function, batched=True)
    tokenized_val_dataset = val_dataset.map(tokenize_function, batched=True)

    # Remove original "body" and "__index_level_0__" columns as they are no longer needed
    tokenized_train_dataset = tokenized_train_dataset.remove_columns(["body"])
    tokenized_val_dataset = tokenized_val_dataset.remove_columns(["body"])
    
    # Rename 'label' to 'labels' for Trainer compatibility
    tokenized_train_dataset = tokenized_train_dataset.rename_column("label", "labels")
    tokenized_val_dataset = tokenized_val_dataset.rename_column("label", "labels")
    
    # Set format for PyTorch
    tokenized_train_dataset.set_format("torch")
    tokenized_val_dataset.set_format("torch")

    # Initialize model
    print(f"\nLoading model for sequence classification: {LLM_CHECKPOINT}...")
    model = AutoModelForSequenceClassification.from_pretrained(LLM_CHECKPOINT, num_labels=2) # Binary classification

    # Configure LoRA
    print("\nConfiguring LoRA...")
    lora_config = LoraConfig(
        r=8, # LoRA attention dimension
        lora_alpha=16, # Alpha parameter for LoRA scaling
        target_modules=["q_lin", "v_lin"], # Modules to apply LoRA to
        lora_dropout=0.1, # Dropout probability for LoRA layers
        bias="none", # Wether to train bias weights, set to 'none' for adapter layers
        task_type="SEQ_CLS", # Sequence Classification
    )
    model = get_peft_model(model, lora_config)
    model.print_trainable_parameters()

    # Define training arguments
    print("\nDefining training arguments...")
    training_args = TrainingArguments(
        output_dir=os.path.join(FINAL_MODEL_PATH, "checkpoints"),
        fp16=True, # Enable for faster training on compatible GPUs
    )
    
    # Define metrics
    metric = evaluate.load("f1")
    def compute_metrics(eval_pred):
        predictions, labels = eval_pred
        predictions = np.argmax(predictions, axis=1)
        return metric.compute(predictions=predictions, references=labels, average="binary")

    # Initialize Trainer
    print("\nInitializing Hugging Face Trainer...")
    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=tokenized_train_dataset,
        eval_dataset=tokenized_val_dataset,
        tokenizer=tokenizer,
        compute_metrics=compute_metrics,
    )

    # Train the model
    print("\nStarting model training...")
    trainer.train()
    print("Model training complete.")

    # Save the fine-tuned model
    print(f"\nSaving fine-tuned model to: {training_args.output_dir}")
    trainer.save_model(training_args.output_dir)
    tokenizer.save_pretrained(training_args.output_dir) # Save tokenizer with the model
    print("Fine-tuned model and tokenizer saved successfully.")

    print("\nLLM fine-tuning script finished.")


if __name__ == "__main__":
    main()

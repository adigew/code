import os
import pandas as pd

df = pd.read_excel('models.xlsx')

base_eval_dir = 'scripts/evaluation/decoder_only/base'
finetune_dir = 'scripts/training/decoder_only/fine_tune'
ft_eval_dir = 'scripts/evaluation/decoder_only/fine_tune'

os.makedirs(base_eval_dir, exist_ok=True)
os.makedirs(finetune_dir, exist_ok=True)
os.makedirs(ft_eval_dir, exist_ok=True)

ZERO_SHOT_TEMPLATE = """import os
os.environ["HF_HUB_DISABLE_SSL_VERIFY"] = "1"
import time
import json
import torch
import pandas as pd
from tqdm import tqdm
from transformers import AutoTokenizer, AutoModelForCausalLM, BitsAndBytesConfig
from sklearn.metrics import accuracy_score, precision_recall_fscore_support

def generate_prompt(text):
    return f\"\"\"Analyze the following email and determine if it is Phishing (1) or Legitimate (0).
Provide ONLY the number 1 or 0 as your response.

Email:
{text}

Prediction: \"\"\"

def evaluate_model():
    model_id = "%s"
    datasets = {
        "mixed": "datasets/final/test_mixed.csv",
        "turkish": "datasets/final/test_turkish.csv"
    }
    output_dir = "reports/evaluation/decoder_only/base"
    use_4bit = %s
    
    print(f"Loading {model_id}...")
    
    tokenizer = AutoTokenizer.from_pretrained(model_id, trust_remote_code=True)
    
    if use_4bit:
        print("Applying 4-bit Quantization...")
        quant_config = BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_compute_dtype=torch.bfloat16,
            bnb_4bit_use_double_quant=True,
            bnb_4bit_quant_type="nf4"
        )
        model = AutoModelForCausalLM.from_pretrained(model_id, quantization_config=quant_config, device_map="auto", trust_remote_code=True)
    else:
        print("Loading in native 16-bit precision...")
        model = AutoModelForCausalLM.from_pretrained(model_id, torch_dtype=torch.bfloat16, device_map="auto", trust_remote_code=True)
    
    model.eval()
    os.makedirs(output_dir, exist_ok=True)

    for ds_name, dataset_path in datasets.items():
        print(f"\\n--- Evaluating on {ds_name} dataset ---")
        start_time = time.time()
        df = pd.read_csv(dataset_path)
        y_true = df['label'].tolist()
        y_pred = []
        
        for index, row in tqdm(df.iterrows(), total=len(df)):
            prompt = generate_prompt(row['text'])
            inputs = tokenizer(prompt, return_tensors="pt").to(model.device)
            
            with torch.no_grad():
                outputs = model.generate(**inputs, max_new_tokens=5, pad_token_id=tokenizer.eos_token_id, do_sample=False)
                
            predicted_text = tokenizer.decode(outputs[0], skip_special_tokens=True).split("Prediction:")[-1].strip()
            
            if "1" in predicted_text and "0" not in predicted_text: pred = 1
            elif "0" in predicted_text and "1" not in predicted_text: pred = 0
            elif predicted_text.startswith("1"): pred = 1
            elif predicted_text.startswith("0"): pred = 0
            else: pred = -1
                
            y_pred.append(pred)

        end_time = time.time()
        
        valid_indices = [i for i, p in enumerate(y_pred) if p != -1]
        y_true_valid = [y_true[i] for i in valid_indices]
        y_pred_valid = [y_pred[i] for i in valid_indices]
        
        precision, recall, f1, _ = precision_recall_fscore_support(y_true_valid, y_pred_valid, average='binary', zero_division=0)
        accuracy = accuracy_score(y_true_valid, y_pred_valid)
        
        max_memory_allocated = torch.cuda.max_memory_allocated() / (1024 ** 3) if torch.cuda.is_available() else 0
        
        results = {
            "model_id": model_id,
            "dataset": ds_name,
            "quantization_4bit": use_4bit,
            "metrics": {"accuracy": accuracy, "f1_score": f1, "format_errors": len(df) - len(valid_indices)},
            "performance": {"total_inference_time_sec": end_time - start_time, "max_vram_allocated_gb": max_memory_allocated}
        }
        
        out_file = os.path.join(output_dir, f"%s_zeroshot_{ds_name}.json")
        with open(out_file, "w") as f:
            json.dump(results, f, indent=4)
            
        print(f"F1 Score ({ds_name}): {f1:.4f} | Accuracy: {accuracy:.4f} | VRAM: {max_memory_allocated:.2f} GB")

if __name__ == "__main__":
    evaluate_model()
"""

FINETUNE_TEMPLATE = """import os
os.environ["HF_HUB_DISABLE_SSL_VERIFY"] = "1"
import torch
import pandas as pd
from datasets import Dataset
from trl import SFTTrainer
from transformers import TrainingArguments
from unsloth import FastLanguageModel

# --- Configuration Constants ---
MODEL_ID = "%s"
USE_4BIT = %s
OUTPUT_DIR = "models_v3/decoder_only/fine_tune/%s_lora"
MAX_SEQ_LENGTH = 2048

def formatting_prompts_func(examples):
    texts = examples["text"]
    labels = examples["label"]
    formatted_texts = []
    for text, label in zip(texts, labels):
        prompt = f\"\"\"Analyze the following email and determine if it is Phishing (1) or Legitimate (0).\\nProvide ONLY the number 1 or 0 as your response.\\n\\nEmail:\\n{text}\\n\\nPrediction: {label}\"\"\"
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
"""

LORA_EVAL_TEMPLATE = """import os
os.environ["HF_HUB_DISABLE_SSL_VERIFY"] = "1"
import time
import json
import torch
import pandas as pd
from tqdm import tqdm
from transformers import AutoTokenizer, AutoModelForCausalLM, BitsAndBytesConfig
from peft import PeftModel
from sklearn.metrics import accuracy_score, precision_recall_fscore_support

def generate_prompt(text):
    return f\"\"\"Analyze the following email and determine if it is Phishing (1) or Legitimate (0).
Provide ONLY the number 1 or 0 as your response.

Email:
{text}

Prediction: \"\"\"

def evaluate_lora():
    base_model_id = "%s"
    lora_weights_dir = "models_v3/decoder_only/fine_tune/%s_lora"
    datasets = {
        "mixed": "datasets/final/test_mixed.csv",
        "turkish": "datasets/final/test_turkish.csv"
    }
    output_dir = "reports/evaluation/decoder_only/fine_tune"
    use_4bit = %s
    
    print(f"Loading Base Model {base_model_id}...")
    
    tokenizer = AutoTokenizer.from_pretrained(base_model_id, trust_remote_code=True)
    
    if use_4bit:
        print("Applying 4-bit Quantization (Base)...")
        quant_config = BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_compute_dtype=torch.bfloat16,
            bnb_4bit_use_double_quant=True,
            bnb_4bit_quant_type="nf4"
        )
        base_model = AutoModelForCausalLM.from_pretrained(base_model_id, quantization_config=quant_config, device_map="auto", trust_remote_code=True)
    else:
        print("Loading Base in native 16-bit precision...")
        base_model = AutoModelForCausalLM.from_pretrained(base_model_id, torch_dtype=torch.bfloat16, device_map="auto", trust_remote_code=True)
    
    print(f"Loading LoRA Adapters from {lora_weights_dir}...")
    model = PeftModel.from_pretrained(base_model, lora_weights_dir)
    model.eval()
    
    os.makedirs(output_dir, exist_ok=True)

    for ds_name, dataset_path in datasets.items():
        print(f"\\n--- Evaluating on {ds_name} dataset ---")
        start_time = time.time()
        df = pd.read_csv(dataset_path)
        y_true = df['label'].tolist()
        y_pred = []
        
        for index, row in tqdm(df.iterrows(), total=len(df)):
            prompt = generate_prompt(row['text'])
            inputs = tokenizer(prompt, return_tensors="pt").to(model.device)
            
            with torch.no_grad():
                outputs = model.generate(**inputs, max_new_tokens=5, pad_token_id=tokenizer.eos_token_id, do_sample=False)
                
            predicted_text = tokenizer.decode(outputs[0], skip_special_tokens=True).split("Prediction:")[-1].strip()
            
            if "1" in predicted_text and "0" not in predicted_text: pred = 1
            elif "0" in predicted_text and "1" not in predicted_text: pred = 0
            elif predicted_text.startswith("1"): pred = 1
            elif predicted_text.startswith("0"): pred = 0
            else: pred = -1
                
            y_pred.append(pred)

        end_time = time.time()
        
        valid_indices = [i for i, p in enumerate(y_pred) if p != -1]
        y_true_valid = [y_true[i] for i in valid_indices]
        y_pred_valid = [y_pred[i] for i in valid_indices]
        
        precision, recall, f1, _ = precision_recall_fscore_support(y_true_valid, y_pred_valid, average='binary', zero_division=0)
        accuracy = accuracy_score(y_true_valid, y_pred_valid)
        
        max_memory_allocated = torch.cuda.max_memory_allocated() / (1024 ** 3) if torch.cuda.is_available() else 0
        
        results = {
            "model_id": base_model_id,
            "lora_weights": lora_weights_dir,
            "dataset": ds_name,
            "quantization_4bit": use_4bit,
            "metrics": {"accuracy": accuracy, "f1_score": f1, "format_errors": len(df) - len(valid_indices)},
            "performance": {"total_inference_time_sec": end_time - start_time, "max_vram_allocated_gb": max_memory_allocated}
        }
        
        out_file = os.path.join(output_dir, f"%s_finetuned_{ds_name}.json")
        with open(out_file, "w") as f:
            json.dump(results, f, indent=4)
            
        print(f"F1 Score ({ds_name}): {f1:.4f} | Accuracy: {accuracy:.4f} | VRAM: {max_memory_allocated:.2f} GB")

if __name__ == "__main__":
    evaluate_lora()
"""

counter = 0
for idx, row in df.iterrows():
    if row['Type'] != 'Decoder Only': continue
        
    model_id = str(row['Link']).strip()
    if pd.isna(model_id) or model_id == 'nan': continue
        
    model_name = str(row['Model']).strip()
    safe_name = model_name.replace(' ', '_').replace('.', '_').replace('-', '_').lower()
    
    # 4-bit flag logic: >= 1.5B parameters get quantized
    use_4bit = any(x in model_name for x in ['1.5B', '2B', '3B', '4B'])
    
    # Write Zero-Shot Eval
    zs_path = os.path.join(base_eval_dir, f"evaluate_{safe_name}_zeroshot.py")
    with open(zs_path, 'w', encoding='utf-8') as f:
        f.write(ZERO_SHOT_TEMPLATE % (model_id, use_4bit, safe_name))
        
    # Write Fine-Tune
    ft_path = os.path.join(finetune_dir, f"finetune_{safe_name}.py")
    with open(ft_path, 'w', encoding='utf-8') as f:
        f.write(FINETUNE_TEMPLATE % (model_id, use_4bit, safe_name))
        
    # Write Fine-Tune Eval
    ft_eval_path = os.path.join(ft_eval_dir, f"evaluate_{safe_name}_finetuned.py")
    with open(ft_eval_path, 'w', encoding='utf-8') as f:
        f.write(LORA_EVAL_TEMPLATE % (model_id, safe_name, use_4bit, safe_name))

    counter += 1

print(f"Successfully regenerated scripts with multi-dataset eval for {counter} models.")

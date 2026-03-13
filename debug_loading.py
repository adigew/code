import torch
from transformers import AutoTokenizer, AutoModelForCausalLM, BitsAndBytesConfig
import os

model_id = "microsoft/Phi-4-mini-instruct"
print(f"Testing loading {model_id}...")

try:
    tokenizer = AutoTokenizer.from_pretrained(model_id, trust_remote_code=True)
    print("Tokenizer loaded successfully.")
    
    quant_config = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_compute_dtype=torch.bfloat16,
        bnb_4bit_use_double_quant=True,
        bnb_4bit_quant_type="nf4"
    )
    
    print("Loading model...")
    model = AutoModelForCausalLM.from_pretrained(
        model_id, 
        quantization_config=quant_config, 
        device_map="auto", 
        trust_remote_code=True
    )
    print("Model loaded successfully.")
except Exception as e:
    import traceback
    traceback.print_exc()

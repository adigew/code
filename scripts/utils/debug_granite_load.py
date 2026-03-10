import os
os.environ["HF_HUB_DISABLE_SSL_VERIFY"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"
import torch
import time
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig

MODEL_ID = "ibm-granite/granite-4.0-h-350m"

def test_load():
    print(f"Step 1: Loading Tokenizer...")
    start = time.time()
    tokenizer = AutoTokenizer.from_pretrained(MODEL_ID, trust_remote_code=True, local_files_only=True)
    print(f"Tokenizer loaded in {time.time() - start:.2f}s")

    print(f"\nStep 2: Loading Model (Native FP16, CPU only first to test architecture stability)...")
    start = time.time()
    try:
        # Testing without quantization and on CPU to isolate CUDA/BNB issues
        model = AutoModelForCausalLM.from_pretrained(
            MODEL_ID,
            trust_remote_code=True,
            local_files_only=True,
            device_map={"": "cpu"}, # Force CPU
            torch_dtype=torch.float32 # Use standard float for CPU stability
        )
        print(f"Model loaded on CPU in {time.time() - start:.2f}s")
    except Exception as e:
        print(f"FAILED CPU LOAD: {e}")
        return

    print(f"\nStep 3: Loading Model (4-bit, GPU)...")
    start = time.time()
    try:
        bnb_config = BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_compute_dtype=torch.bfloat16,
            bnb_4bit_quant_type="nf4"
        )
        # Testing with explicit device map
        model_gpu = AutoModelForCausalLM.from_pretrained(
            MODEL_ID,
            quantization_config=bnb_config,
            trust_remote_code=True,
            local_files_only=True,
            device_map={"": 0} # Force GPU 0
        )
        print(f"Model loaded on GPU (4-bit) in {time.time() - start:.2f}s")
    except Exception as e:
        print(f"FAILED GPU 4-BIT LOAD: {e}")

if __name__ == "__main__":
    test_load()

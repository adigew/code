import pandas as pd
from transformers import AutoTokenizer
import matplotlib.pyplot as plt
import os

def analyze_lengths():
    model_id = "unsloth/Phi-3-mini-4k-instruct"
    datasets = {
        "mixed": "datasets/final/test_mixed.csv",
        "turkish": "datasets/final/test_turkish.csv"
    }
    limit = 768
    
    print(f"Loading tokenizer: {model_id}...")
    tokenizer = AutoTokenizer.from_pretrained(model_id, trust_remote_code=True)
    
    for name, path in datasets.items():
        print(f"\n--- Analyzing {name} dataset ---")
        df = pd.read_csv(path)
        texts = df['text'].astype(str).tolist()
        
        print(f"Calculating token lengths for {len(texts)} samples...")
        # Since datasets are large, we'll use a sample or process in batches if needed
        # For mixed (17k), we'll do it all if memory allows, otherwise sample 5k
        if len(texts) > 5000:
            print("Large dataset detected, sampling 5,000 records for distribution analysis.")
            import random
            texts = random.sample(texts, 5000)
            
        token_lengths = [len(tokenizer.encode(t)) for t in texts]
        
        within_limit = [l for l in token_lengths if l <= limit]
        percentage = (len(within_limit) / len(token_lengths)) * 100
        
        print(f"Dataset: {name}")
        print(f"Total tokens analyzed: {len(token_lengths)}")
        print(f"Percentage fitting within {limit} tokens: {percentage:.2f}%")
        print(f"Average length: {sum(token_lengths)/len(token_lengths):.2f}")
        print(f"Max length: {max(token_lengths)}")
        print(f"Min length: {min(token_lengths)}")

if __name__ == "__main__":
    analyze_lengths()

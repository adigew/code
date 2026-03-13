import torch
from transformers import AutoTokenizer, AutoModelForCausalLM, BitsAndBytesConfig

model_id = "microsoft/Phi-4-mini-instruct"
tokenizer = AutoTokenizer.from_pretrained(model_id, trust_remote_code=True)
if tokenizer.pad_token is None:
    tokenizer.pad_token = tokenizer.eos_token

print("Loading model (No Quantization)...")
model = AutoModelForCausalLM.from_pretrained(
    model_id, 
    torch_dtype=torch.float16,
    device_map="auto", 
    trust_remote_code=True,
    attn_implementation="eager"
)

prompt = "Analyze the following email and determine if it is Phishing (1) or Legitimate (0).\nEmail: Hello world.\nPrediction: "
inputs = tokenizer(prompt, return_tensors="pt").to(model.device)

print(f"Input IDs shape: {inputs['input_ids'].shape}")

print("Testing Manual Forward Pass...")
try:
    with torch.no_grad():
        outputs = model(input_ids=inputs["input_ids"], attention_mask=inputs["attention_mask"])
        logits = outputs.logits
        print(f"Logits shape: {logits.shape}")
        
        # Get last token logits
        last_token_logits = logits[:, -1, :]
        print(f"Last token logits shape: {last_token_logits.shape}")
        
        # Test softmax
        probs = torch.nn.functional.softmax(last_token_logits, dim=-1)
        print(f"Probs shape: {probs.shape}")
        
        # Get prediction
        pred = torch.argmax(probs, dim=-1)
        print(f"Prediction: {pred.item()}")
        print("Decoded Prediction:", tokenizer.decode(pred))

except Exception as e:
    import traceback
    traceback.print_exc()

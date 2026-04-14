import torch
from transformers import AutoTokenizer, AutoModelForCausalLM
from peft import PeftModel

def check_logits():
    model_id = "unsloth/Llama-3.2-1B-Instruct"
    adapter_path = r"c:\Users\nesil.bor\Desktop\Folders\master\thesis\code\models_v3\decoder_only\fine_tune\llama_3_2_1b_instruct_lora"
    
    tokenizer = AutoTokenizer.from_pretrained(model_id)
    model = AutoModelForCausalLM.from_pretrained(model_id, torch_dtype=torch.float16, device_map="auto")
    model = PeftModel.from_pretrained(model, adapter_path)
    
    test_text = "ACİL: Hesabınız askıya alındı. Şifrenizi yenilemek için bu linke tıklayın. admin-paneli üzerinden giriş yapın."
    prompt = f"""Analyze the following email and determine if it is Phishing (1) or Legitimate (0).
Provide ONLY the number 1 or 0 as your response.

Email:
{test_text}

Prediction: """

    inputs = tokenizer(prompt, return_tensors="pt").to(model.device)
    with torch.no_grad():
        outputs = model(**inputs)
        logits = outputs.logits[0, -1, :]
    
    # Try different ways to get token IDs
    id_0_direct = tokenizer.convert_tokens_to_ids("0")
    id_1_direct = tokenizer.convert_tokens_to_ids("1")
    
    id_0_encoded = tokenizer.encode("0", add_special_tokens=False)[-1]
    id_1_encoded = tokenizer.encode("1", add_special_tokens=False)[-1]
    
    # Also check if there's a space-prefixed version
    id_0_space = tokenizer.encode(" 0", add_special_tokens=False)[-1]
    id_1_space = tokenizer.encode(" 1", add_special_tokens=False)[-1]

    print(f"ID 0 Direct: {id_0_direct}, Logit: {logits[id_0_direct].item() if id_0_direct is not None else 'N/A'}")
    print(f"ID 1 Direct: {id_1_direct}, Logit: {logits[id_1_direct].item() if id_1_direct is not None else 'N/A'}")
    print(f"ID 0 Encoded: {id_0_encoded}, Logit: {logits[id_0_encoded].item()}")
    print(f"ID 1 Encoded: {id_1_encoded}, Logit: {logits[id_1_encoded].item()}")
    print(f"ID 0 Space: {id_0_space}, Logit: {logits[id_0_space].item()}")
    print(f"ID 1 Space: {id_1_space}, Logit: {logits[id_1_space].item()}")
    
    probs = torch.softmax(torch.tensor([logits[id_0_encoded], logits[id_1_encoded]]), dim=0)
    print(f"Probs (0, 1): {probs.tolist()}")

if __name__ == "__main__":
    check_logits()

import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification, AutoModelForCausalLM
from peft import PeftModel
import os

# Copying logic from interpretability_analysis.py but only for printing
def generate_prompt(text):
    return f"""Analyze the following email and determine if it is Phishing (1) or Legitimate (0).
Provide ONLY the number 1 or 0 as your response.

Email:
{text}

Prediction: """

def get_pred(model, tokenizer, text, is_decoder=False):
    full_input = generate_prompt(text) if is_decoder else text
    inputs = tokenizer(full_input, return_tensors="pt", truncation=True, max_length=768).to(model.device)
    
    with torch.no_grad():
        outputs = model(**inputs)
        logits = outputs.logits
    
    if is_decoder:
        last_logit = logits[0, -1, :]
        id_0 = tokenizer.encode("0", add_special_tokens=False)[-1]
        id_1 = tokenizer.encode("1", add_special_tokens=False)[-1]
        probs = torch.softmax(torch.tensor([last_logit[id_0], last_logit[id_1]]), dim=0)
        label = "Phishing" if last_logit[id_1] > last_logit[id_0] else "Safe"
        return label, probs.tolist()
    else:
        pred_id = torch.argmax(logits, dim=-1).item()
        probs = torch.softmax(logits[0], dim=-1)
        label = "Phishing" if pred_id == 1 else "Safe"
        return label, probs.tolist()

def run_analysis():
    enc_p = r"c:\Users\nesil.bor\Desktop\Folders\master\thesis\code\models_v3\encoder_only\fine_tune\mmbert_base"
    dec_p = r"c:\Users\nesil.bor\Desktop\Folders\master\thesis\code\models_v3\decoder_only\fine_tune\llama_3_2_1b_instruct_lora"
    
    examples = [
        "ACİL: Hesabınız askıya alındı. Şifrenizi yenilemek için bu linke tıklayın. admin-paneli üzerinden giriş yapın.",
        "Sayın Yönetim Kurulu Üyesi, Kurumsal ağımızda güvenlik güncellemesi yapılacaktır. Lütfen buraya tıklayarak oturum açınız.",
        "Tebrikler! 1.000.000 TL ödül kazandınız. Ödülünüzü almak için hemen bu formu doldurun.",
        "Toplantı notlarını ekte gönderiyorum. Yarın saat 10:00'da görüşmek üzere."
    ]

    print("Loading Models for verification...")
    enc_tokenizer = AutoTokenizer.from_pretrained(enc_p)
    enc_model = AutoModelForSequenceClassification.from_pretrained(enc_p, device_map="auto", torch_dtype=torch.float16)
    
    dec_tokenizer = AutoTokenizer.from_pretrained(dec_p)
    base_dec = AutoModelForCausalLM.from_pretrained("unsloth/Llama-3.2-1B-Instruct", device_map="auto", torch_dtype=torch.float16)
    dec_model = PeftModel.from_pretrained(base_dec, dec_p)
    dec_model.eval()

    print("\n--- TEST RESULTS ---\n")
    for i, text in enumerate(examples):
        print(f"EXAMPLE {i+1}: {text[:50]}...")
        
        # mmBERT
        p_enc, prob_enc = get_pred(enc_model, enc_tokenizer, text, is_decoder=False)
        print(f"  [mmBERT]  Prediction: {p_enc} | Probs (Safe/Phish): {prob_enc}")
        
        # Llama
        p_dec, prob_dec = get_pred(dec_model, dec_tokenizer, text, is_decoder=True)
        print(f"  [Llama]   Prediction: {p_dec} | Probs (0/1): {prob_dec}")
        print("-" * 30)

if __name__ == "__main__":
    run_analysis()

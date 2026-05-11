import os
import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification, AutoModelForCausalLM
from peft import PeftModel
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np

# Global byte decoder for Llama/GPT-2 tokenizers
def get_byte_decoder():
    bs = list(range(ord("!"), ord("~") + 1)) + list(range(ord("¡"), ord("¬") + 1)) + list(range(ord("®"), ord("ÿ") + 1))
    cs = bs[:]
    n = 0
    for b in range(256):
        if b not in bs:
            bs.append(b)
            cs.append(256 + n)
            n += 1
    return {chr(n): b for n, b in zip(cs, bs)}

BYTE_DECODER = get_byte_decoder()

def clean_token(token, is_decoder=False):
    if is_decoder:
        try:
            byte_array = bytes([BYTE_DECODER[c] for c in token])
            token = byte_array.decode('utf-8', errors='replace')
        except Exception:
            pass
    return token.replace(" ", " ").replace("_", " ").replace("##", "").replace("Ġ", " ").replace("Ċ", "\n").strip()

def get_attention_and_pred(model, tokenizer, text, is_decoder=False):
    # Added Instruction Prompt Integration
    if is_decoder:
        prompt = f"Task: Phishing Detection. Analyze the email and output 1 for Phishing, 0 for Safe.\n\nEmail: {text}\n\nOutcome: "
        inputs = tokenizer(prompt, return_tensors="pt").to(model.device)
    else:
        inputs = tokenizer(text, return_tensors="pt", truncation=True, max_length=512).to(model.device)
        
    raw_tokens = tokenizer.convert_ids_to_tokens(inputs['input_ids'][0])
    display_tokens = [clean_token(t, is_decoder=is_decoder) for t in raw_tokens]
    
    with torch.no_grad():
        outputs = model(**inputs, output_attentions=True)
        attentions = outputs.attentions
        logits = outputs.logits
        
    if is_decoder:
        last_logit = logits[0, -1, :]
        id_0 = tokenizer.encode("0", add_special_tokens=False)[-1]
        id_1 = tokenizer.encode("1", add_special_tokens=False)[-1]
        pred_label = "Phishing" if last_logit[id_1] > last_logit[id_0] else "Güvenli"
    else:
        pred_id = torch.argmax(logits, dim=-1).item()
        pred_label = "Phishing" if pred_id == 1 else "Güvenli"

    last_layer_attn = attentions[-1][0]
    avg_attn = torch.mean(last_layer_attn, dim=0).cpu().numpy()
    
    if is_decoder:
        attention_slice = avg_attn[-1, :].copy()
        attention_slice[0] = 0 # filter attention sink
        # Normalize local to content
        window = attention_slice[5:-2] # skip prompt start and end
        if window.max() > 0:
            attention_slice[5:-2] = (window - window.min()) / (window.max() - window.min())
    else:
        attention_slice = avg_attn[0, :].copy()
        
    return display_tokens, attention_slice, pred_label

def generate_combined_xai_plot(text, true_label, output_path):
    enc_path = r"c:\Users\nesil.bor\Desktop\Folders\master\thesis\code\models_v3\encoder_only\fine_tune\mmbert_base"
    dec_path = r"c:\Users\nesil.bor\Desktop\Folders\master\thesis\code\models_v3\decoder_only\fine_tune\llama_3_2_1b_instruct_lora"
    
    print("Loading Models for Visualization...")
    enc_tok = AutoTokenizer.from_pretrained(enc_path)
    enc_mod = AutoModelForSequenceClassification.from_pretrained(enc_path, output_attentions=True, device_map="auto")
    
    dec_tok = AutoTokenizer.from_pretrained(dec_path)
    base_dec = AutoModelForCausalLM.from_pretrained("unsloth/Llama-3.2-1B-Instruct", output_attentions=True, device_map="auto")
    dec_mod = PeftModel.from_pretrained(base_dec, dec_path).eval()
    
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(15, 8))
    
    # Encoder
    tokens_e, attn_e, pred_e = get_attention_and_pred(enc_mod, enc_tok, text, is_decoder=False)
    sns.heatmap([attn_e[:40]], annot=np.array([tokens_e[:40]]), fmt="", cmap="YlOrRd", ax=ax1, cbar=False)
    ax1.set_title(f"mmBERT (Encoder-Only) | Gerçek Label: {true_label} | Tahmin: {pred_e}", fontweight='bold')
    
    # Decoder
    tokens_d, attn_d, pred_d = get_attention_and_pred(dec_mod, dec_tok, text, is_decoder=True)
    sns.heatmap([attn_d[:40]], annot=np.array([tokens_d[:40]]), fmt="", cmap="YlOrRd", ax=ax2, cbar=False)
    ax2.set_title(f"Llama-3.2-1B (Decoder-Only) | Gerçek Label: {true_label} | Tahmin: {pred_d}", fontweight='bold')
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=300)
    print(f"Plot saved to {output_path}")

if __name__ == "__main__":
    test_text = "Sayın kullanici, hesabinizda supheli bir hareket tespit edilmistir. Lutfen su linke tiklayarak dogrulayin: http://is.bt/dogrula"
    generate_combined_xai_plot(test_text, "Phishing", "figures/combined_xai_test.png")

import os
import torch
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import textwrap
from transformers import AutoTokenizer, AutoModelForSequenceClassification, AutoModelForCausalLM
from peft import PeftModel

# Global settings for visual consistency
plt.rcParams['font.family'] = 'DejaVu Sans'

def clean_token(token):
    return token.replace(" ", " ").replace("_", " ").replace("##", "").replace("Ġ", " ").replace("Ċ", "\n").strip()

def generate_prompt(text):
    return f"""Task: Analyze this email for phishing. 
Step 1: Explain the sender, link, and tone to determine potential risk.
Step 2: Conclusion - Classification (1 for Phishing, 0 for Legitimate).

Email:
{text}

Explanation: """

def get_attention_and_pred(model, tokenizer, text, is_decoder=False):
    if is_decoder:
        prefix = "Task: Analyze this email for phishing. \nStep 1: Explain the sender, link, and tone to determine potential risk.\nStep 2: Conclusion - Classification (1 for Phishing, 0 for Legitimate).\n\nEmail:\n"
        suffix = "\n\nExplanation: "
        
        prefix_ids = tokenizer.encode(prefix, add_special_tokens=True)
        text_ids = tokenizer.encode(text, add_special_tokens=False)
        suffix_ids = tokenizer.encode(suffix, add_special_tokens=False)
        
        full_ids = prefix_ids + text_ids + suffix_ids
        inputs = {'input_ids': torch.tensor([full_ids]).to(model.device),
                  'attention_mask': torch.ones(1, len(full_ids)).to(model.device)}
                  
        start_idx = len(prefix_ids)
        end_idx = len(prefix_ids) + len(text_ids)
    else:
        inputs = tokenizer(text, return_tensors="pt", truncation=True, max_length=768).to(model.device)
        start_idx = 1
        end_idx = inputs['input_ids'].shape[1] - 1
        
    with torch.no_grad():
        outputs = model(**inputs, output_attentions=True)
        logits = outputs.logits
        last_layer_attn = outputs.attentions[-1][0]
        
    avg_attn = torch.mean(last_layer_attn, dim=0).cpu().numpy()
    target_ids = inputs['input_ids'][0][start_idx:end_idx].tolist()
    
    # Official Byte-to-Unicode mapping for Llama/GPT-2 tokenizers
    def get_byte_map():
        bs = list(range(ord("!"), ord("~") + 1)) + list(range(ord("¡"), ord("¬") + 1)) + list(range(ord("®"), ord("ÿ") + 1))
        cs = bs[:]
        n = 0
        for b in range(256):
            if b not in bs:
                bs.append(b)
                cs.append(256 + n)
                n += 1
        return {chr(n): b for n, b in zip(cs, bs)}
    
    byte_decoder = get_byte_map()
    
    display_tokens = []
    for i in range(len(target_ids)):
        if is_decoder:
            raw_t = tokenizer.convert_ids_to_tokens([target_ids[i]])[0]
            # Map back to original bytes using the byte_decoder
            try:
                byte_array = bytes([byte_decoder[c] for c in raw_t])
                t_str = byte_array.decode('utf-8', errors='replace')
            except Exception:
                t_str = raw_t # fallback
            
            # Clean structural markers but keep content
            t_str = t_str.replace("Ġ", " ").replace("Ċ", "\n").replace(" ", " ")
        else:
            t_str = tokenizer.decode([target_ids[i]]).replace("##", "").strip()
            
        if not t_str.strip():
            t_str = "-"
        display_tokens.append(t_str)

    if is_decoder:
        attention_slice = avg_attn[-1, start_idx:end_idx].copy()
        if attention_slice.max() > 0:
            attention_slice = (attention_slice - attention_slice.min()) / (attention_slice.max() - attention_slice.min() + 1e-8)
            
        last_logit = logits[0, -1, :]
        id_0 = tokenizer.encode("0", add_special_tokens=False)[-1]
        id_1 = tokenizer.encode("1", add_special_tokens=False)[-1]
        pred_label = "Phishing" if last_logit[id_1] > last_logit[id_0] else "Legitimate"
    else:
        attention_slice = avg_attn[0, start_idx:end_idx].copy()
        if attention_slice.max() > 0:
            attention_slice = (attention_slice - attention_slice.min()) / (attention_slice.max() - attention_slice.min() + 1e-8)
            
        pred_id = torch.argmax(logits, dim=-1).item()
        pred_label = "Phishing" if pred_id == 1 else "Legitimate"

    return display_tokens, attention_slice, pred_label, 0, len(display_tokens)

def run_final_plots(examples):
    enc_path = r"c:\Users\nesil.bor\Desktop\Folders\master\thesis\code\models_v3\encoder_only\fine_tune\mmbert_base"
    dec_path = r"c:\Users\nesil.bor\Desktop\Folders\master\thesis\code\models_v3\decoder_only\fine_tune\llama_3_2_1b_instruct_lora"
    
    out_dir = os.path.join(os.path.dirname(__file__), "..", "figures", "thesis")
    os.makedirs(out_dir, exist_ok=True)
    
    print("Loading Models...")
    enc_tok = AutoTokenizer.from_pretrained(enc_path)
    enc_mod = AutoModelForSequenceClassification.from_pretrained(enc_path, output_attentions=True, device_map="auto", torch_dtype=torch.float16)
    
    dec_tok = AutoTokenizer.from_pretrained(dec_path)
    base_dec = AutoModelForCausalLM.from_pretrained("unsloth/Llama-3.2-1B-Instruct", output_attentions=True, device_map="auto", torch_dtype=torch.float16)
    dec_mod = PeftModel.from_pretrained(base_dec, dec_path).eval()

    for idx, item in enumerate(examples):
        print(f"Plotting Example {idx+1}...")
        text, true_label = item['text'], item['label']
        
        # Create figure for vertical heatmap layout
        fig = plt.figure(figsize=(10, 14))
        gs = fig.add_gridspec(2, 1, height_ratios=[1, 0.2], hspace=0.3)
        gs_heat = gs[0].subgridspec(1, 2, wspace=0.1)
        
        ax_enc = fig.add_subplot(gs_heat[0])
        ax_dec = fig.add_subplot(gs_heat[1])
        ax_txt = fig.add_subplot(gs[1])
        
        # 1. Encoder (Vertical Heatmap)
        tok_e, attn_e, pred_e, s_e, e_e = get_attention_and_pred(enc_mod, enc_tok, text, is_decoder=False)
        sns.heatmap(attn_e[s_e:e_e].reshape(-1, 1), annot=np.array(tok_e[s_e:e_e]).reshape(-1, 1), fmt="", cmap="YlOrRd", ax=ax_enc, cbar=False, annot_kws={'size': 11})
        ax_enc.set_title(f"mmBERT (Encoder-Only)\nPrediction: {pred_e}", fontweight='bold', color='darkblue', fontsize=11)
        ax_enc.set_xticks([])
        ax_enc.set_yticks([])
        
        # 2. Decoder (Vertical Heatmap)
        tok_d, attn_d, pred_d, s_d, e_d = get_attention_and_pred(dec_mod, dec_tok, text, is_decoder=True)
        sns.heatmap(attn_d[s_d:e_d].reshape(-1, 1), annot=np.array(tok_d[s_d:e_d]).reshape(-1, 1), fmt="", cmap="YlOrRd", ax=ax_dec, cbar=False, annot_kws={'size': 11})
        ax_dec.set_title(f"Llama-3.2 (Decoder-Only)\nPrediction: {pred_d}", fontweight='bold', color='darkgreen', fontsize=11)
        ax_dec.set_xticks([])
        ax_dec.set_yticks([])
        
        # Set elegant global Ground Truth title at the top once
        true_label_en = "Legitimate" if true_label == "Güvenli" else "Phishing"
        fig.suptitle(f"Ground Truth: {true_label_en}", fontsize=14, fontweight='bold', color='black', y=0.96)
        
        # Adjust top margin to prevent suptitle overlap with subplots
        plt.subplots_adjust(top=0.91)
        
        # 3. Polished Rationale (Causality)
        ax_txt.axis('off')
        wrapped_rationale_tr = textwrap.fill(f"[TR]: {item['curated_rationale']}", width=95)
        wrapped_rationale_en = textwrap.fill(f"[EN]: {item['curated_rationale_en']}", width=95)
        
        full_bilingual_text = f"{wrapped_rationale_tr}\n\n{wrapped_rationale_en}"
        
        ax_txt.text(0.05, 0.95, f"DECODER-ONLY MODEL NEDENSELLİĞİ (CAUSALITY RATIONALE):", fontsize=11, fontweight='bold', color='#1b5e20', transform=ax_txt.transAxes)
        ax_txt.text(0.05, 0.70, full_bilingual_text, 
                   fontsize=9.5, family='sans-serif', verticalalignment='top', 
                   bbox=dict(boxstyle='round,pad=0.8', facecolor='#e8f5e9', alpha=0.9, edgecolor='#2e7d32'),
                   transform=ax_txt.transAxes)
        
        # Save to the subfolder figures/thesis/
        output_file1 = os.path.join(out_dir, f"phishing_interpretability_final_{idx+1}.png")
        plt.savefig(output_file1, dpi=300, bbox_inches='tight')
        
        # Also save directly to figures/ for LaTeX compilation safety
        output_file2 = os.path.join(os.path.dirname(out_dir), f"phishing_interpretability_final_{idx+1}.png")
        plt.savefig(output_file2, dpi=300, bbox_inches='tight')
        print(f"Saved: {output_file1} and {output_file2}")
        plt.close()

if __name__ == "__main__":
    final_curated_examples = [
        {
            "filename": "fig_4_5_academic_safe",
            "text": "Sayın Prof. Dr. Yılmaz, Yeni akademik bildirimiz hakkında kısa bir bilgilendirme göndermek istedik. Bildiri özetini ekte bulabilirsiniz; ayrıca eğitim materyallerine https://training.example.com adresinden erişebilirsiniz.",
            "label": "Güvenli",
            "curated_rationale": "E-posta, akademik bir hitap ile başlamakta ve profesyonel bir üslup taşımaktadır. Bağlantı adresi (training.example.com) kurumsal bir alt alan adı yapısına sahiptir ve herhangi bir aciliyet veya tehdit unsuru içermemektedir.",
            "curated_rationale_en": "The email begins with an academic salutation and maintains a professional tone. The link address (training.example.com) has a corporate subdomain structure and does not contain any element of urgency or threat."
        },
        {
            "filename": "fig_4_6_training_safe",
            "text": "Sayın Katılımcımız, Eğitim programımıza kaydınız başarıyla tamamlanmıştır. Kayıt bilgileriniz ve program takvimi için aşağıdaki bağlantıyı ziyaret edebilirsiniz. https://egitim.ornek.com/kayit-onayi",
            "label": "Güvenli",
            "curated_rationale": "Mesaj, bir kayıt onay sürecine dair şeffaf ve beklenen bir bilgilendirme içermektedir. Kullanılan dil kurumsal standartlara uygundur ve bağlantı adresi (egitim.ornek.com) meşru bir yapı sergilemektedir.",
            "curated_rationale_en": "The message contains transparent and expected information regarding a registration approval process. The language used complies with corporate standards, and the link address (egitim.ornek.com) exhibits a legitimate structure."
        },
        {
            "filename": "fig_4_7_urgent_phish",
            "text": "Sayın kullanıcı, Hesabınızla ilgili ciddi bir güvenlik problemi tespit edilmiştir. Lütfen aşağıdaki bağlantıya tıklayın ve giriş bilgilerinizı hemen doğrulayın: verify@isbtgiwyza.com",
            "label": "Phishing",
            "curated_rationale": "Kullanıcıyı panikletmeye yönelik bir 'güvenlik problemi' uyarısı ve sahte bir aciliyet hissi içermektedir. Doğrulama için verilen bağlantı adresi (isbtgiwyza.com) kurumsal kimlikten yoksun ve şüpheli rastgele karakterler içermektedir.",
            "curated_rationale_en": "It contains a 'security problem' warning and a false sense of urgency aimed at panicking the user. The link address provided for verification (isbtgiwyza.com) lacks corporate identity and contains suspicious random characters."
        },
        {
            "filename": "fig_4_8_corporate_phish",
            "text": "Sayın Yetkili, Tüm birimlerimizin ortak güvenlik çerçevesi içinde, sistem güncellemeleri kapsamında hesap bilgilerinizin doğrulanması gerekmektedir. Lütfen aşağıdaki bağlantıyı ziyaret ederek bilgilerinizi güncelleyin: http://acct-secure-01.local:8080/reset?uid=xy9z",
            "label": "Phishing",
            "curated_rationale": "Sistem güncellemesi bahanesiyle kullanıcıdan hassas bilgiler talep edilmektedir. Bağlantı adresi (local/reset) kurumsal bir portal yerine şüpheli bir sıfırlama parametresi içermekte ve otorite figürü taklidi yapılmaktadır.",
            "curated_rationale_en": "Sensitive information is being requested from the user under the guise of a system update. The link address (local/reset) contains a suspicious reset parameter instead of a corporate portal, and an authority figure is being impersonated."
        },
        {
            "filename": "fig_4_9_financial_bias",
            "text": "Değerli Müşterimiz, Bankamızın güvenlik politikaları kapsamında son yaptığınız işlemlerin doğrulanması gerekmektedir. Lütfen aşağıdaki güvenli bağlantıyı kullanarak sistemimize giriş yapınız ve verilerinizi onaylayınız. https://banka-onay.internal/guvenlik-dogrulama",
            "label": "Phishing",
            "curated_rationale": "Banka taklidi yapılarak 'güvenlik politikası' adı altında kullanıcı verilerine erişilmeye çalışılmaktadır. 'Banka-onay' gibi jenerik ve şüpheli bir alan adı kullanımı, tipik bir oltalama (phishing) karakteristiğidir.",
            "curated_rationale_en": "There is an attempt to access user data under the guise of a 'security policy' by impersonating a bank. The use of a generic and suspicious domain name like 'banka-onay' is a typical phishing characteristic."
        }
    ]
    
    run_final_plots(final_curated_examples)

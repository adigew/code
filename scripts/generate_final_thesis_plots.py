import os
import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification, AutoModelForCausalLM
from peft import PeftModel
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import textwrap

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
    full_input = generate_prompt(text) if is_decoder else text
    inputs = tokenizer(full_input, return_tensors="pt", truncation=True, max_length=768).to(model.device)
    raw_tokens = tokenizer.convert_ids_to_tokens(inputs['input_ids'][0])
    display_tokens = [clean_token(t) for t in raw_tokens] 
    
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
        attention_slice[0] = 0 # filter sink
        try:
            email_parts = [i for i, t in enumerate(raw_tokens) if "Email" in t]
            expl_parts = [i for i, t in enumerate(raw_tokens) if "Explanation" in t]
            start_idx = email_parts[0] + 2 if email_parts else 0
            end_idx = expl_parts[0] - 1 if expl_parts else len(display_tokens)
        except:
            start_idx, end_idx = 0, len(display_tokens)
        
        window_attn = attention_slice[start_idx:end_idx]
        if window_attn.max() > 0:
            attention_slice[start_idx:end_idx] = (window_attn - window_attn.min()) / (window_attn.max() - window_attn.min() + 1e-8)
    else:
        attention_slice = avg_attn[0, :].copy()
        start_idx, end_idx = 0, len(display_tokens)
        
    return display_tokens, attention_slice, pred_label, start_idx, end_idx

def run_final_plots(examples):
    enc_path = r"c:\Users\nesil.bor\Desktop\Folders\master\thesis\code\models_v3\encoder_only\fine_tune\mmbert_base"
    dec_path = r"c:\Users\nesil.bor\Desktop\Folders\master\thesis\code\models_v3\decoder_only\fine_tune\llama_3_2_1b_instruct_lora"
    
    os.makedirs("figures/thesis", exist_ok=True)
    
    print("Loading Models...")
    enc_tok = AutoTokenizer.from_pretrained(enc_path)
    enc_mod = AutoModelForSequenceClassification.from_pretrained(enc_path, output_attentions=True, device_map="auto", torch_dtype=torch.float16)
    
    dec_tok = AutoTokenizer.from_pretrained(dec_path)
    base_dec = AutoModelForCausalLM.from_pretrained("unsloth/Llama-3.2-1B-Instruct", output_attentions=True, device_map="auto", torch_dtype=torch.float16)
    dec_mod = PeftModel.from_pretrained(base_dec, dec_path).eval()

    for idx, item in enumerate(examples):
        print(f"Plotting Example {idx+1}...")
        text, true_label = item['text'], item['label']
        
        # Create figure with 3 rows
        fig = plt.figure(figsize=(15, 12))
        gs = fig.add_gridspec(3, 1, height_ratios=[1, 1, 0.7])
        
        ax_enc = fig.add_subplot(gs[0])
        ax_dec = fig.add_subplot(gs[1])
        ax_txt = fig.add_subplot(gs[2])
        
        # 1. Encoder
        tok_e, attn_e, pred_e, s_e, e_e = get_attention_and_pred(enc_mod, enc_tok, text, is_decoder=False)
        sns.heatmap([attn_e[s_e:e_e]], annot=np.array([tok_e[s_e:e_e]]), fmt="", cmap="YlOrRd", ax=ax_enc, cbar=False)
        ax_enc.set_title(f"mmBERT (Encoder-Only) | Gerçek: {true_label} | Tahmin: {pred_e}", fontweight='bold', color='darkblue', fontsize=12)
        ax_enc.set_xticks([])
        
        # 2. Decoder
        tok_d, attn_d, pred_d, s_d, e_d = get_attention_and_pred(dec_mod, dec_tok, text, is_decoder=True)
        sns.heatmap([attn_d[s_d:e_d]], annot=np.array([tok_d[s_d:e_d]]), fmt="", cmap="YlOrRd", ax=ax_dec, cbar=False)
        ax_dec.set_title(f"Llama-3.2 (Decoder-Only) | Gerçek: {true_label} | Tahmin: {pred_d} (Sink-filtered)", fontweight='bold', color='darkgreen', fontsize=12)
        ax_dec.set_xticks([])
        
        # 3. Polished Rationale (Causality)
        ax_txt.axis('off')
        wrapped_rationale = textwrap.fill(item['curated_rationale'], width=100)
        ax_txt.text(0.02, 0.95, f"DECODER-ONLY MODEL NEDENSELLİĞİ (CAUSALITY RATIONALE):", fontsize=11, fontweight='bold', color='#1b5e20', transform=ax_txt.transAxes)
        ax_txt.text(0.02, 0.82, wrapped_rationale, 
                   fontsize=12, family='sans-serif', verticalalignment='top', 
                   bbox=dict(boxstyle='round,pad=0.8', facecolor='#e8f5e9', alpha=0.9, edgecolor='#2e7d32'),
                   transform=ax_txt.transAxes)
        
        plt.tight_layout()
        output_file = f"figures/thesis/phishing_interpretability_final_{idx+1}.png"
        plt.savefig(output_file, dpi=300, bbox_inches='tight')
        plt.close()

if __name__ == "__main__":
    final_curated_examples = [
        {
            "text": "Sayın Prof. Dr. Yılmaz, Yeni akademik bildirimiz hakkında kısa bir bilgilendirme göndermek istedik. Bildiri özetini ekte bulabilirsiniz; ayrıca eğitim materyallerine https://training.example.com adresinden erişebilirsiniz.",
            "label": "Güvenli",
            "curated_rationale": "E-posta, akademik bir hitap ile başlamakta ve profesyonel bir üslup taşımaktadır. Bağlantı adresi (training.example.com) kurumsal bir alt alan adı yapısına sahiptir ve herhangi bir aciliyet veya tehdit unsuru içermemektedir."
        },
        {
            "text": "Sayın Katılımcımız, Eğitim programımıza kaydınız başarıyla tamamlanmıştır. Kayıt bilgileriniz ve program takvimi için aşağıdaki bağlantıyı ziyaret edebilirsiniz. https://egitim.ornek.com/kayit-onayi",
            "label": "Güvenli",
            "curated_rationale": "Mesaj, bir kayıt onay sürecine dair şeffaf ve beklenen bir bilgilendirme içermektedir. Kullanılan dil kurumsal standartlara uygundur ve bağlantı adresi (egitim.ornek.com) meşru bir yapı sergilemektedir."
        },
        {
            "text": "Sayın kullanıcı, Hesabınızla ilgili ciddi bir güvenlik problemi tespit edilmiştir. Lütfen aşağıdaki bağlantıya tıklayın ve giriş bilgilerinizı hemen doğrulayın: 🔗 verify@isbtgiwyza.com",
            "label": "Phishing",
            "curated_rationale": "Kullanıcıyı panikletmeye yönelik bir 'güvenlik problemi' uyarısı ve sahte bir aciliyet hissi içermektedir. Doğrulama için verilen bağlantı adresi (isbtgiwyza.com) kurumsal kimlikten yoksun ve şüpheli rastgele karakterler içermektedir."
        },
        {
            "text": "Sayın Yetkili, Tüm birimlerimizin ortak güvenlik çerçevesi içinde, sistem güncellemeleri kapsamında hesap bilgilerinizin doğrulanması gerekmektedir. Lütfen aşağıdaki bağlantıyı ziyaret ederek bilgilerinizi güncelleyin: http://acct-secure-01.local:8080/reset?uid=xy9z",
            "label": "Phishing",
            "curated_rationale": "Sistem güncellemesi bahanesiyle kullanıcıdan hassas bilgiler talep edilmektedir. Bağlantı adresi (local/reset) kurumsal bir portal yerine şüpheli bir sıfırlama parametresi içermekte ve otorite figürü taklidi yapılmaktadır."
        },
        {
            "text": "Değerli Müşterimiz, Bankamızın güvenlik politikaları kapsamında son yaptığınız işlemlerin doğrulanması gerekmektedir. Lütfen aşağıdaki güvenli bağlantıyı kullanarak sistemimize giriş yapınız ve verilerinizi onaylayınız. https://banka-onay.internal/guvenlik-dogrulama",
            "label": "Phishing",
            "curated_rationale": "Banka taklidi yapılarak 'güvenlik politikası' adı altında kullanıcı verilerine erişilmeye çalışılmaktadır. 'Banka-onay' gibi jenerik ve şüpheli bir alan adı kullanımı, tipik bir oltalama (phishing) karakteristiğidir."
        }
    ]
    
    run_final_plots(final_curated_examples)

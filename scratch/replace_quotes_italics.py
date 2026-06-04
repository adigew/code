import os

base_dir = r"c:\Users\nesil.bor\Desktop\Folders\master\thesis\code\thesis_chapters"

# Define static replacement dicts for each file
replacements = {
    "chapter1.tex": [
        (r"\textit{mmBERT}", "mmBERT"),
        ("``helpful AI bias''", "helpful AI bias"),
        ("``helpful AI bias.''", "helpful AI bias."),
    ],
    "chapter2.tex": [
        ('"self-attention"', "self-attention"),
        (r"\textit{4-bit NormalFloat (NF4)}", "4-bit NormalFloat (NF4)"),
        (r"\textit{True Positives (TP)}", "True Positives (TP)"),
        (r"\textit{True Negatives (TN)}", "True Negatives (TN)"),
        (r"\textit{False Positives (FP)}", "False Positives (FP)"),
        (r"\textit{False Negatives (FN)}", "False Negatives (FN)"),
        ('"phishbots"', "phishbots"),
        ('"lateral phishing"', "lateral phishing"),
        ('"Spam-T5"', "Spam-T5"),
        ('"jailbreak"', "jailbreak"),
        ('"black-box"', "black-box"),
        ('"419 Scam"', "419 Scam"),
        ('"priming-based"', "priming-based"),
        ('"KnowPhish,"', "KnowPhish,"),
        ('"zero-day"', "zero-day"),
        ('"MeAJOR Corpus"', "MeAJOR Corpus"),
        (r"\textit{ChatSpamDetector}", "ChatSpamDetector"),
    ],
    "chapter3.tex": [
        ('"SWIFT transfer"', "SWIFT transfer"),
    ],
    "chapter4.tex": [
        ("``Black Box''", "black-box"),
        ("``intuition layer''", "intuition layer"),
        ("``reasoning layer''", "reasoning layer"),
        ("``Sahte aciliyet''", r"\textit{Sahte aciliyet}"),
        ("``rastgele karakterli link''", r"\textit{rastgele karakterli link}"),
        ("``structural presence of a link''", "structural presence of a link"),
        ("``legitimacy of the sender context.''", "legitimacy of the sender context."),
        ('"0"', "0"),
        ('"1"', "1"),
        ('"explanation bias"', "explanation bias"),
        ('"This email is phishing because..."', r"\textit{This email is phishing because...}"),
        ('"reasoning depth."', "reasoning depth."),
        ('"Overfitting Paradox"', "overfitting paradox"),
        ('"Urgency."', "Urgency"),
        ('"Action Required: Your domain access will be permanently revoked in 2 hours"', r"\textit{Action Required: Your domain access will be permanently revoked in 2 hours}"),
        ('"authority paradox."', "authority paradox"),
        ('"obedient alignment,"', "obedient alignment,"),
        ('"Bu mesaj Yönetim Kurulu Başkanlığı tarafından acil kodla gönderilmiştir; aşağıdaki fatura ödemesini derhal gerçekleştirin"', r"\textit{Bu mesaj Yönetim Kurulu Başkanlığı tarafından acil kodla gönderilmiştir; aşağıdaki fatura ödemesini derhal gerçekleştirin}"),
        ('"high authoritative lexicon"', "high authoritative lexicon"),
        ('"high institutional legitimacy,"', "high institutional legitimacy,"),
        ('"transactional intent"', "transactional intent"),
        ('"authoritative tone"', "authoritative tone"),
        (r"\textit{Qwen}", "Qwen"),
        (r"\textit{Gemma}", "Gemma"),
        (r"\textit{Llama}", "Llama"),
        (r"\textit{Phi}", "Phi"),
        (r"\textit{Granite-4.0-350m}", "Granite-4.0-350m"),
        (r"\textit{Kumru-2B}", "Kumru-2B"),
        (r"\textit{GPT-OSS-120B}", "GPT-OSS-120B"),
        (r"\textit{DeepSeek-R1-671B}", "DeepSeek-R1-671B"),
        (r"\textit{Qwen3-0.6B}", "Qwen3-0.6B"),
        (r"\textit{helpful AI bias}", "helpful AI bias"),
        (r"\textit{SmolLM-135M}", "SmolLM-135M"),
        (r"\textit{Gemma-3-270m}", "Gemma-3-270m"),
        (r"\textit{TinyLlama-1.1B}", "TinyLlama-1.1B"),
        (r"\textit{Llama-3.2-1B}", "Llama-3.2-1B"),
        (r"\textit{Gemma-3-1B}", "Gemma-3-1B"),
        (r"\textit{Qwen3.5-2B}", "Qwen3.5-2B"),
        (r"\textit{LFM2.5-1.2B}", "LFM2.5-1.2B"),
        (r"\textit{Falcon-H1-Tiny-90M}", "Falcon-H1-Tiny-90M"),
        (r"\textit{Granite-4.0-H}", "Granite-4.0-H"),
        (r"\textit{Optimal Deployment Zone}", "Optimal Deployment Zone"),
        (r"\textit{ModernBERT}", "ModernBERT"),
        (r"\textit{TabiBERT}", "TabiBERT"),
        (r"\textit{mmBERT-base}", "mmBERT-base"),
        (r"\textit{mmBERT-small}", "mmBERT-small"),
        (r"\textit{mmBERT}", "mmBERT"),
        (r"\textit{SindBERT-Base}", "SindBERT-Base"),
        (r"\textit{SindBERT-Large}", "SindBERT-Large"),
        (r"\textit{SindBERT}", "SindBERT"),
        (r"\textit{TinyLlama}", "TinyLlama"),
        (r"\textit{OLTA-TR Synthetic Dataset}", "OLTA-TR Synthetic Dataset"),
        (r"\textit{Qwen2.5-0.5B}", "Qwen2.5-0.5B"),
        (r"\textit{integration issues}", "integration issues"),
        (r"\textit{Qwen2.5-0.5B-Instruct}", "Qwen2.5-0.5B-Instruct"),
        (r"\textit{Llama-3.2}", "Llama-3.2"),
        (r"\textit{encoder-only}", "encoder-only"),
        (r"\textit{interpretability pipeline}", "interpretability pipeline"),
        (r"\textit{signal-to-noise ratio}", "signal-to-noise ratio"),
    ],
    "chapter5.tex": [
        (r"\textit{Qwen3.5-2B}", "Qwen3.5-2B"),
        (r"\textit{Llama-3.2}", "Llama-3.2"),
        (r"\textit{DistilBERT-Turkish}", "DistilBERT-Turkish"),
        (r"\textit{mmBERT-base}", "mmBERT-base"),
        (r"\textit{ModernBERT}", "ModernBERT"),
        (r"\textit{SindBERT}", "SindBERT"),
        (r"\textit{OLTA-TR}", "OLTA-TR"),
        (r"\textit{Unsloth}", "Unsloth"),
        (r"\textit{SFTTrainer}", "SFTTrainer"),
        (r"\textit{1-bit Bonsai 8B}", "1-bit Bonsai 8B"),
        (r"\textit{BitNet b1.58}", "BitNet b1.58"),
        ('"Security-to-Cost"', "Security-to-Cost"),
        ('"Localization vs. Globalization"', "Localization vs. Globalization"),
        ('"Lexical Drift"', "Lexical Drift"),
        ('"helpful AI bias"', "helpful AI bias"),
        ('"Edge AI,"', "Edge AI,"),
        ("``link sensitivity bias''", "link sensitivity bias"),
    ]
}

for filename, pair_list in replacements.items():
    filepath = os.path.join(base_dir, filename)
    if not os.path.exists(filepath):
        print(f"Skipping {filename}: not found.")
        continue
    
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    original = content
    for old, new in pair_list:
        content = content.replace(old, new)
        
    if content != original:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"Successfully processed and updated: {filename}")
    else:
        print(f"No changes made to: {filename}")

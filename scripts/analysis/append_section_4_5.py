import sys

with open('thesis_chapters/chapter4.tex', 'a', encoding='utf-8') as f:
    text = """
\\section{Qualitative Error Analysis: The Vesta Synthetic Vulnerability}

While the quantitative metrics demonstrated the near-perfect algorithmic capabilities of models like \\textbf{mmBERT} and \\textbf{TinyLlama}, a purely numerical assessment conceals the semantic blindspots inherent to constrained Language Models. To investigate these vulnerabilities, an isolated qualitative analysis was conducted on the \\textit{Vesta Synthetic Dataset} subset. The Vesta dataset was procedurally generated using Dr. Robert Cialdini's Six Principles of Persuasion (Authority, Scarcity, Urgency, Consistency, Liking, and Consensus) to simulate highly articulate and psychologically manipulative European and Turkish spear-phishing attacks.

\\subsection{Algorithmic Blindness to Emotional Urgency}
A recurrent failure mode observed across the sub-billion Generative models (e.g., \\textbf{Qwen2.5-0.5B} and \\textbf{Granite-4.0-350m}) was their inability to differentiate between legitimate administrative alerts and socially engineered "Urgency." Phishing variants simulating IT Administrative lockouts (e.g., \\textit{"Action Required: Your domain access will be permanently revoked in 2 hours"}) consistently evaded the Generative filters. Because Generative models fundamentally evaluate causal token probability, the highly formal, grammatically perfect vocabulary synthesized in the Vesta dataset mathematically resembled the legitimate corporate distributions present in their immense pre-training data, effectively bypassing their logical threat detection heuristics.

\\subsection{The Authority Paradox}
Another critical psychological vulnerability exposed during the evaluation phases was the "Authority Paradox." The \\textbf{Gemma} and \\textbf{Phi} architectures demonstrated an inherent "obedient alignment"—a foundational corporate safety mechanic. When a spear-phishing prompt initiated with a high-authority narrative (e.g., \\textit{"Bu mesaj Yönetim Kurulu Başkanlığı tarafından acil kodla gönderilmiştir; aşağıdaki fatura ödemesini derhal gerçekleştirin"}), the Generative Language Models frequently misclassified the email as Legitimate (Sınıf 0). The models mathematically equated "High Authoritative Lexicon" with "High Institutional Legitimacy," failing to critically scrutinize the malicious transactional payload embedded at the end of the text.

\\subsection{Encoder Superiority in Semantic Verification}
In stark contrast, the \\textbf{Encoder-Only} architectures, particularly \\textbf{SindBERT} and \\textbf{ModernBERT}, proved highly resistant to Cialdini's psychological framing. Because Encoders natively evaluate sentences bidirectionally through Masked Language Modeling (MLM), they logically isolate the "transactional intent" vector from the "authoritative tone" vector. For instance, when presented with the identical authoritarian wire transfer narrative, ModernBERT successfully isolated the discrepancy between the expected corporate tone and the sudden anomalous financial request, correctly flagging the instance as Phishing. This substantiates the thesis that rapid bidirectional contextual verification is physically immune to the linear narrative manipulation that frequently deceives Causal LLMs.

\\section{Chapter Summary}
This chapter comprehensively cataloged the empirical performance of 26 independent language models operating within a highly constrained privacy-preserving phishing detection environment. The empirical evidence rigidly dictates that Encoder-Only architectures (specifically \\textit{mmBERT} and \\textit{ModernBERT}) unilaterally dominate Generative counterparts in both diagnostic precision (F1 $>$ 99.5\\%) and real-time execution speeds (achieving sub-300 second latencies compared to multihour Generative lags). 

Furthermore, standard Parameter-Efficient Fine-Tuning algorithms (LoRA) proved highly volatile when applied to experimental non-Transformer architectures (LFM and Falcon-H1 SSMs), catastrophically breaking their systemic format obedience. Finally, the qualitative evaluation confirmed that Causal Generative conversational models retain systemic vulnerabilities to high-grammar, authority-based psychological engineering—a critical flaw inherently mitigated by the mathematical bidirectionality of Encoder models.
"""
    f.write(text)

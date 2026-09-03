import re

bib_path = r"c:\Users\nesil.bor\Desktop\Folders\master\thesis\code\thesis_chapters\thesis.bib"

with open(bib_path, "r", encoding="utf-8") as f:
    bib_content = f.read()

# Dictionary of key mappings from @misc / arXiv to official peer-reviewed proceedings:
# Format: { bib_key: new_bib_entry_string }

updates = {
    # XLM-RoBERTa -> ACL 2020
    "xlm_roberta2019": """@inproceedings{xlm_roberta2019,
    title = {Unsupervised Cross-lingual Representation Learning at Scale},
    author = {Conneau, Alexis and Khandelwal, Kartikay and Goyal, Naman and Chaudhary, Vishrav and Wenzek, Guillaume and Guzmán, Francisco and Grave, Edouard and Ott, Myle and Zettlemoyer, Luke and Stoyanov, Veselin},
    booktitle = {Proceedings of the 58th Annual Meeting of the Association for Computational Linguistics (ACL)},
    pages = {8440--8451},
    year = {2020},
    doi = {10.18653/v1/2020.acl-main.747},
    url = {https://aclanthology.org/2020.acl-main.747/}
}""",

    # mDeBERTa v3 -> ICLR 2023 or DeBERTa v3 (ICLR 2023)
    "mdeberta2021": """@inproceedings{mdeberta2021,
    title = {{DeBERTaV3}: Improving {DeBERTa} using {ELECTRA}-Style Pre-Training with Gradient-Disentangled Embedding Sharing},
    author = {He, Pengcheng and Gao, Jianfeng and Chen, Weizhu},
    booktitle = {The Eleventh International Conference on Learning Representations (ICLR)},
    year = {2023},
    url = {https://openreview.net/forum?id=Is2D9yP2AL}
}""",

    # LoRA -> ICLR 2022 (hu2021lora or hu2022lora)
    "hu2021lora": """@inproceedings{hu2021lora,
    title = {{LoRA}: Low-Rank Adaptation of Large Language Models},
    author = {Hu, Edward J and Shen, Yelong and Wallis, Phillip and Allen-Zhu, Zeyuan and Li, Yuanzhi and Wang, Shean and Wang, Lu and Chen, Weizhu},
    booktitle = {International Conference on Learning Representations (ICLR)},
    year = {2022},
    url = {https://openreview.net/forum?id=nZe9yyeeF8a}
}""",

    # Qwen2.5 / Qwen technical report -> arXiv / official report (Qwen team)
    # ModernBERT -> arXiv 2024 (warner2024smarter)
    # Llama 3 -> arXiv 2024 (dubey2024llama)
    # Gemma -> arXiv 2024 (team2024gemma)
    # Falcon -> NeurIPS / arXiv
}

print("Script template ready.")

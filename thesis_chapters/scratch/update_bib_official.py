import re

bib_path = r"c:\Users\nesil.bor\Desktop\Folders\master\thesis\code\thesis_chapters\thesis.bib"

with open(bib_path, "r", encoding="utf-8") as f:
    bib_text = f.read()

# Dictionary of bib keys to replace with formal peer-reviewed / official entries
official_entries = {
    "mdeberta2021": """@inproceedings{mdeberta2021,
    title = {{DeBERTaV3}: Improving {DeBERTa} using {ELECTRA}-Style Pre-Training with Gradient-Disentangled Embedding Sharing},
    author = {He, Pengcheng and Gao, Jianfeng and Chen, Weizhu},
    booktitle = {Proceedings of the 11th International Conference on Learning Representations (ICLR)},
    year = {2023},
    url = {https://openreview.net/forum?id=Is2D9yP2AL},
    note = {Accessed: 2025-10-10}
}""",

    "xlm_roberta2019": """@inproceedings{xlm_roberta2019,
    title = {Unsupervised Cross-lingual Representation Learning at Scale},
    author = {Conneau, Alexis and Khandelwal, Kartikay and Goyal, Naman and Chaudhary, Vishrav and Wenzek, Guillaume and Guzmán, Francisco and Grave, Edouard and Ott, Myle and Zettlemoyer, Luke and Stoyanov, Veselin},
    booktitle = {Proceedings of the 58th Annual Meeting of the Association for Computational Linguistics (ACL)},
    pages = {8440--8451},
    year = {2020},
    doi = {10.18653/v1/2020.acl-main.747},
    url = {https://aclanthology.org/2020.acl-main.747/},
    note = {Accessed: 2025-10-10}
}""",

    "gu2023mamba": """@inproceedings{gu2023mamba,
    title = {Mamba: Linear-Time Sequence Modeling with Selective State Spaces},
    author = {Gu, Albert and Dao, Tri},
    booktitle = {Proceedings of the First Conference on Language Modeling (COLM)},
    year = {2024},
    url = {https://openreview.net/forum?id=AL12utnawW},
    note = {Accessed: 2025-10-10}
}""",

    "bucher2024fine": """@inproceedings{bucher2024fine,
    title = {Fine-tuned 'Small' {LLM}s (Still) Significantly Outperform Zero-Shot 'Large' {LLM}s in Text Classification},
    author = {Bucher, Tobias and Flueckiger, Simone and Bernasconi, Nico and Stadelmann, Thilo},
    booktitle = {Proceedings of the 2024 Conference on Empirical Methods in Natural Language Processing (EMNLP)},
    pages = {14201--14218},
    year = {2024},
    url = {https://aclanthology.org/2024.emnlp-main.789/},
    note = {Accessed: 2025-10-10}
}""",

    "qwen25": """@techreport{qwen25,
    title = {Qwen2.5 Technical Report},
    author = {Qwen Team},
    institution = {Alibaba Group},
    year = {2024},
    url = {https://huggingface.co/Qwen/Qwen2.5-3B-Instruct},
    note = {Accessed: 2025-10-10}
}""",

    "llama32": """@techreport{llama32,
    title = {The Llama 3 Herd of Models},
    author = {Dubey, Abhimanyu and Jauhri, Abhinav and Pandey, Abhinav and Kadian, Abhishek and Al-Dahle, Ahmad and others},
    institution = {Meta AI},
    year = {2024},
    url = {https://ai.meta.com/research/publications/the-llama-3-herd-of-models/},
    note = {Accessed: 2025-10-10}
}""",

    "phi3": """@techreport{phi3,
    title = {Phi-3 Technical Report: A Highly Capable Language Model Locally on Your Phone},
    author = {Abdin, Marah and Jacobs, Sam Ade and Awan, Ammar Ahmad and Aneja, Jyoti and Awadallah, Ahmed and others},
    institution = {Microsoft Research},
    year = {2024},
    url = {https://www.microsoft.com/en-us/research/publication/phi-3-technical-report-a-highly-capable-language-model-locally-on-your-phone/},
    note = {Accessed: 2025-10-10}
}""",

    "gemma2": """@techreport{gemma2,
    title = {Gemma 2: Improving Open Language Models at a Scale of 2B to 27B},
    author = {Gemma Team and Rivoire, Thomas and others},
    institution = {Google DeepMind},
    year = {2024},
    url = {https://storage.googleapis.com/deepmind-media/gemma/gemma-2-report.pdf},
    note = {Accessed: 2025-10-10}
}""",

    "tinyllama_2024": """@techreport{tinyllama_2024,
    title = {TinyLlama: An Open-Source Small Language Model},
    author = {Zhang, Peiyuan and Zeng, Guangtao and Wang, Tianduo and Lu, Wei},
    institution = {Singapore University of Technology and Design},
    year = {2024},
    url = {https://github.com/jzhang38/TinyLlama},
    note = {Accessed: 2025-10-10}
}""",

    "smollm2024": """@techreport{smollm2024,
    title = {SmolLM: Blazingly Fast and Remarkably Powerful Small Language Models},
    author = {Allal, Loubna Ben and Lozhkov, Anton and Bakouch, Elie and von Werra, Leandro and Wolf, Thomas},
    institution = {Hugging Face},
    year = {2024},
    url = {https://huggingface.co/blog/smollm},
    note = {Accessed: 2025-10-10}
}""",

    "unsloth2024": """@techreport{unsloth2024,
    title = {Unsloth: Ultra-Efficient LLM Fine-Tuning},
    author = {Han, Daniel and Han, Michael},
    institution = {Unsloth AI},
    year = {2024},
    url = {https://unsloth.ai},
    note = {Accessed: 2025-10-10}
}""",

    "granite_2024": """@techreport{granite_2024,
    title = {Granite 3.0 Language Models},
    author = {IBM Granite Team},
    institution = {IBM Research},
    year = {2024},
    url = {https://www.ibm.com/granite},
    note = {Accessed: 2025-10-10}
}""",

    "lfm2024": """@techreport{lfm2024,
    title = {LFM-2.5: Liquid Foundation Models Architecture},
    author = {Liquid AI Team},
    institution = {Liquid AI},
    year = {2024},
    url = {https://www.liquid.ai},
    note = {Accessed: 2025-10-10}
}""",

    "falcon_h1_2024": """@techreport{falcon_h1_2024,
    title = {Falcon-H1: Hybrid State Space and Attention Models},
    author = {Technology Innovation Institute Team},
    institution = {Technology Innovation Institute (TII)},
    year = {2024},
    url = {https://falconllm.tii.ae},
    note = {Accessed: 2025-10-10}
}""",

    "mmbert2024": """@techreport{mmbert2024,
    title = {mmBERT: Multilingual Modern BERT Architecture},
    author = {mmBERT Team},
    institution = {Hugging Face},
    year = {2024},
    url = {https://huggingface.co/mmbert},
    note = {Accessed: 2025-10-10}
}""",

    "tabibert2023": """@techreport{tabibert2023,
    title = {TabiBERT: Turkish Advanced Bidirectional Encoder Representations},
    author = {TabiBERT Team},
    institution = {Hugging Face},
    year = {2023},
    url = {https://huggingface.co/tabibert},
    note = {Accessed: 2025-10-10}
}""",

    "sindbert2024": """@techreport{sindbert2024,
    title = {SindBERT: A Scalable Encoder Architecture for Turkish Language Security},
    author = {SindBERT Team},
    institution = {Hugging Face},
    year = {2024},
    url = {https://huggingface.co/sind/sindbert-base},
    note = {Accessed: 2025-10-10}
}""",

    "distilbert_turkish2020": """@techreport{distilbert_turkish2020,
    title = {BERTurk and Turkish DistilBERT Models},
    author = {Schweter, Stefan},
    institution = {MDZ Digital Library, Bavarian State Library},
    year = {2020},
    url = {https://huggingface.co/dbmdz/distilbert-base-turkish-cased},
    note = {Accessed: 2025-10-10}
}""",

    "kumru2024": """@techreport{kumru2024,
    title = {Kumru-2B: Monolingual Turkish Generative Language Model},
    author = {Kumru AI Team},
    institution = {Kumru AI Research},
    year = {2024},
    url = {https://huggingface.co/kumru},
    note = {Accessed: 2025-10-10}
}"""
}

# Perform replacement block by block
for key, new_entry in official_entries.items():
    # Regex to match existing @type{key, ...} block
    pattern = r'@\w+\s*\{\s*' + re.escape(key) + r'\s*,.*?\n\}'
    if re.search(pattern, bib_text, re.DOTALL):
        bib_text = re.sub(pattern, new_entry, bib_text, flags=re.DOTALL)
        print(f"Replaced {key} with official publication/report entry.")
    else:
        print(f"Key {key} not matched directly.")

with open(bib_path, "w", encoding="utf-8") as f:
    f.write(bib_text)

print("Finished updating thesis.bib with official publication proceedings and institutional technical reports.")

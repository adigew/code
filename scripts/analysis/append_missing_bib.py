import sys
import os

bib_entries = """
@misc{tabibert2023,
    title = {TabiBERT: Turkish Advanced Bidirectional Encoder Representations from Transformers},
    author = {Er, Yusuf and others},
    year = {2023},
    url = {https://huggingface.co/ytu-ce-cosmos/turkish-base-bert-uncased}
}

@misc{sindbert2024,
    title = {SindBERT: A Highly Scalable Encoder for Turkish Language},
    author = {Sind Team},
    year = {2024},
    url = {https://huggingface.co/sind/sindbert-base}
}

@misc{mmbert2024,
    title = {mmBERT: Multilingual Modern BERT architecture},
    author = {mmBERT Team},
    year = {2024},
    url = {https://huggingface.co/mmbert}
}

@misc{mdeberta2021,
    title = {mDeBERTa v3: Improving Multilingual Pre-training with Replaced Token Detection},
    author = {He, Pengcheng and Gao, Jianfeng and Chen, Weizhu},
    year = {2021},
    eprint={2111.09543},
    archivePrefix={arXiv}
}

@misc{xlm_roberta2019,
    title = {Unsupervised Cross-lingual Representation Learning at Scale},
    author = {Conneau, Alexis and Khandelwal, Kartikay and Goyal, Naman and Chaudhary, Vishrav and Wenzek, Guillaume and Guzmán, Francisco and Grave, Edouard and Ott, Myle and Zettlemoyer, Luke and Stoyanov, Veselin},
    year = {2019},
    eprint={1911.02116},
    archivePrefix={arXiv}
}

@misc{distilbert_turkish2020,
    title = {DistilBERT base Turkish cased},
    author = {Stefan Schweter},
    year = {2020},
    url = {https://huggingface.co/dbmdz/distilbert-base-turkish-cased}
}

@misc{kumru2024,
    title = {Kumru-2B: A Monolingual Turkish Generative Model},
    author = {Kumru AI},
    year = {2024},
    url = {https://huggingface.co/kumru}
}

@misc{lfm2024,
    title = {LFM-2.5: Liquid Foundation Models},
    author = {LFM Team},
    year = {2024},
    url = {https://huggingface.co/liquidai/lfm-2.5-1.2b}
}

@misc{falcon_h1_2024,
    title = {Falcon-H1: Hybrid State Space Model},
    author = {TII},
    year = {2024},
    url = {https://huggingface.co/tiiuae/falcon-h1-tiny-90m}
}

@misc{granite_2024,
    title = {Granite-4.0 Architecture: Advanced Modeling from IBM},
    author = {IBM},
    year = {2024},
    url = {https://huggingface.co/ibm-granite}
}

@misc{tinyllama_2024,
    title = {TinyLlama: An Open-Source Small Language Model},
    author = {Peiyuan Liao and others},
    year = {2024},
    eprint={2401.02385},
    archivePrefix={arXiv}
}
"""

with open('thesis_chapters/thesis.bib', 'a', encoding='utf-8') as f:
    f.write(bib_entries)

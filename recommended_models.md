# Turkish Phishing Detection: Evaluated Models List

This document lists all the models chosen for the comparative analysis in the thesis. The project includes **15 Decoder-Only / Hybrid Models** and **11 Encoder-Only Models**.

## 1. Decoder-Only & Hybrid Models (Generative)
These models are evaluated using both **Zero-Shot** (Base) Generation and **LoRA Fine-Tuning** (Causal LM). Models over 1.5B parameters utilize 4-bit Quantization (Unsloth) to fit within low-resource environments.

| Architecture Type | Model Name | HuggingFace Link |
| :--- | :--- | :--- |
| Decoder Only | **granite-4.0-350m** | [unsloth/granite-4.0-350m-GGUF](https://huggingface.co/unsloth/granite-4.0-350m-GGUF) |
| Hybrid Mamba-2 + Transformer | **Granite-4.0-H-350M (IBM)** | [ibm-granite/granite-4.0-h-350m](https://huggingface.co/ibm-granite/granite-4.0-h-350m) |
| Decoder Only | **gemma-3-270m-it** | [unsloth/gemma-3-270m-it-GGUF](https://huggingface.co/unsloth/gemma-3-270m-it-GGUF) |
| Decoder Only | **gemma-2-2b-it** | [unsloth/gemma-2-2b](https://huggingface.co/unsloth/gemma-2-2b) |
| Decoder Only | **gemma-3-4b-it** | [unsloth/gemma-3-4b-it](https://huggingface.co/unsloth/gemma-3-4b-it) |
| Decoder Only | **Llama-3.2-1B-Instruct** | [unsloth/Llama-3.2-1B-Instruct-GGUF](https://huggingface.co/unsloth/Llama-3.2-1B-Instruct-GGUF) |
| Decoder Only | **Llama-3.2-3B-Instruct** | [unsloth/Llama-3.2-3B-Instruct](https://huggingface.co/unsloth/Llama-3.2-3B-Instruct) |
| Decoder Only | **Phi-4-mini-instruct** | [unsloth/Phi-4-mini-instruct](https://huggingface.co/unsloth/Phi-4-mini-instruct) |
| Decoder Only | **Phi-3-mini-4k-instruct** | [unsloth/Phi-3-mini-4k-instruct](https://huggingface.co/unsloth/Phi-3-mini-4k-instruct) |
| Decoder Only | **Qwen2.5-0.5B-Instruct** | [Qwen/Qwen2.5-0.5B-Instruct-GGUF](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF) |
| Decoder Only | **Qwen3-0.6B** | [Qwen/Qwen3-0.6B](https://huggingface.co/Qwen/Qwen3-0.6B) |
| Decoder Only | **Qwen3.5-0.8B** | [Qwen/Qwen3.5-0.8B](https://huggingface.co/Qwen/Qwen3.5-0.8B) |
| Decoder Only | **Qwen3.5-2B** | [unsloth/Qwen3.5-2B-GGUF](https://huggingface.co/unsloth/Qwen3.5-2B-GGUF) |
| Decoder Only | **LFM2.5-1.2B-Instruct** | [LiquidAI/LFM2.5-1.2B-Instruct](https://huggingface.co/LiquidAI/LFM2.5-1.2B-Instruct) |
| Hybrid SSM | **Falcon-H1-Tiny-90M-Instruct** | [tiiuae/Falcon-H1-Tiny-90M-Instruct-GGUF](https://huggingface.co/tiiuae/Falcon-H1-Tiny-90M-Instruct-GGUF) |
| Decoder Only | **SmolLM-135M-Instruct** | [HuggingFaceTB/SmolLM-135M-Instruct](https://huggingface.co/HuggingFaceTB/SmolLM-135M-Instruct) |
| Decoder Only | **TinyLlama 1.1B** | [TinyLlama/TinyLlama-1.1B-Chat-v1.0](https://huggingface.co/TinyLlama/TinyLlama-1.1B-Chat-v1.0) |

## 2. Encoder-Only Models (Classification)
These models are evaluated through **Full Fine-Tuning** (Sequence Classification) specifically for the binary phishing detection task. Because they are smaller (100M-400M parameters), they are trained in native 16-bit precision without quantization.

| Architecture Type | Model Name | Parameters | HuggingFace Link | Notes |
| :--- | :--- | :--- | :--- | :--- |
| Encoder Only | **BERTurk** | 110M | [dbmdz/bert-base-turkish-cased](https://huggingface.co/dbmdz/bert-base-turkish-cased) | Best Turkish monolingual encoder Turkish-only |
| Encoder Only | **DistilBERT-Turkish** | 68.1M | [dbmdz/distilbert-base-turkish-cased](https://huggingface.co/dbmdz/distilbert-base-turkish-cased) | DistilBERTurk was trained on 7GB of the original training data that was used for training BERTurk, using the cased version of BERTurk as teacher model. |
| Encoder Only | **XLM-RoBERTa-Base** | 270M | [FacebookAI/xlm-roberta-base](https://huggingface.co/FacebookAI/xlm-roberta-base) | Standard multilingual baseline XLM-RoBERTa model pre-trained on 2.5TB of filtered CommonCrawl data containing 100 languages. |
| Encoder Only | **SindBERT-base** | 126M | [SindBERT/SindBERT_base](https://huggingface.co/SindBERT/SindBERT_base) | SindBERT is a family of RoBERTa-based Turkish language models pre-trained from scratch on ~312 GB of Turkish text from mC4, OSCAR23, and Wikipedia. |
| Encoder Only | **SindBERT-large** | 357M | [SindBERT/SindBERT_large](https://huggingface.co/SindBERT/SindBERT_large) | SindBERT is a family of RoBERTa-based Turkish language models pre-trained from scratch on ~312 GB of Turkish text from mC4, OSCAR23, and Wikipedia. |
| Encoder Only | **mDeBERTa-v3** | 278M | [microsoft/mdeberta-v3-base](https://huggingface.co/microsoft/mdeberta-v3-base) | Best multilingual encoder for classification |
| Encoder Only | **ModernBERT-Base** | 149M | [answerdotai/ModernBERT-base](https://huggingface.co/answerdotai/ModernBERT-base) | State-of-the-art encoder (Dec 2024) |
| Encoder Only | **ModernBERT-Large** | 395M | [answerdotai/ModernBERT-large](https://huggingface.co/answerdotai/ModernBERT-large) | Strongest encoder for English emails |
| Encoder Only | **TabiBERT** | ~400M | [boun-tabilab/TabiBERT](https://huggingface.co/boun-tabilab/TabiBERT) | TabiBERT is a modernized encoder-only Transformer model (BERT-style) based on the ModernBERT-base architecture. TabiBERT is pre-trained on 1 trillion tokens of a diverse dataset including Turkish, English, Code, Math with a native context length of up to 8,192 tokens. |
| Encoder Only | **mmBERT-Base** | 307M | [jhu-clsp/mmBERT-base](https://huggingface.co/jhu-clsp/mmBERT-base) | Ideal for Turkish low-resource setting  mmBERT, a state-of-the-art massively multilingual encoder model trained on 3T+ tokens of text in over 1800 languages.  mmBERT builds upon ModernBERT for a blazingly fast architecture, and adds novel components to enable efficient multilingual learning. |
| Encoder Only | **mmBERT-small** | 140M | [jhu-clsp/mmBERT-small](https://huggingface.co/jhu-clsp/mmBERT-small) | Ideal for Turkish low-resource setting  mmBERT, a state-of-the-art massively multilingual encoder model trained on 3T+ tokens of text in over 1800 languages.  mmBERT builds upon ModernBERT for a blazingly fast architecture, and adds novel components to enable efficient multilingual learning. |

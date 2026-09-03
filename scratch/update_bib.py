import re

bib_path = r"c:\Users\nesil.bor\Desktop\Folders\master\thesis\code\thesis_chapters\thesis.bib"

with open(bib_path, 'r', encoding='utf-8') as f:
    content = f.read()

# Pattern mapping for entries needing URLs
url_additions = {
    "karanjai2022targeted": "https://arxiv.org/abs/2301.00665",
    "chen2024peek": "https://arxiv.org/abs/2411.11389",
    "lin2025improving": "https://arxiv.org/abs/2505.00034",
    "dalton2025phreshphish": "https://arxiv.org/abs/2507.10854",
    "mendes2025meajor": "https://arxiv.org/abs/2507.17978",
    "hotouglu2025comprehensive": "https://arxiv.org/abs/2505.03831",
    "labonne2023spam": "https://arxiv.org/abs/2304.01238",
    "belcak2025small": "https://arxiv.org/abs/2506.02153",
    "fatemi2024comparative": "https://arxiv.org/abs/2411.02476",
    "bucher2024fine": "https://arxiv.org/abs/2406.08660",
    "hu2022lora": "https://arxiv.org/abs/2106.09685",
    "dettmers2023qlora": "https://arxiv.org/abs/2305.14314",
    "warner2025smarter": "https://arxiv.org/abs/2412.13663",
    "gu2023mamba": "https://arxiv.org/abs/2312.00752",
    "phi3": "https://arxiv.org/abs/2404.14219",
    "gemma2": "https://arxiv.org/abs/2408.00118",
    "mdeberta2021": "https://arxiv.org/abs/2111.09543",
    "xlm_roberta2019": "https://arxiv.org/abs/1911.02116",
    "tinyllama_2024": "https://arxiv.org/abs/2401.02385",
    "ma2024era": "https://arxiv.org/abs/2402.17764",
    "xiao2024efficient": "https://arxiv.org/abs/2309.17453",
    "conneau2020unsupervised": "https://arxiv.org/abs/1911.02116",
    "hu2020xtreme": "https://arxiv.org/abs/2003.11080",
    "vaswani2017attention": "https://arxiv.org/abs/1706.03762",
    "heiding2024devising": "https://doi.org/10.1109/ACCESS.2024.3377708",
    "melendez2024comparative": "https://doi.org/10.3390/electronics13244877",
    "eze2024analysis": "https://doi.org/10.3390/electronics13101839",
    "trad2024prompt": "https://doi.org/10.3390/make6010018",
    "li2024knowphish": "https://www.usenix.org/conference/usenixsecurity24/presentation/li-yuexin",
    "nazario2006phishing": "https://monkey.org/~jose/wiki/doku.php?id=PhishingCorpus",
    "bonsai8b": "https://prismml.ai/bonsai",
    "paszke2019pytorch": "https://proceedings.neurips.cc/paper/2019/file/bdb729355b85382048b1115283401da8-Paper.pdf",
    "mann1947test": "https://www.jstor.org/stable/2236101"
}

# Web/misc entries that also need note={Accessed: ...} if missing
misc_entries_with_url = [
    "qwen25", "llama32", "smollm2024", "unsloth2024", "tabibert2023",
    "sindbert2024", "mmbert2024", "distilbert_turkish2020", "kumru2024",
    "lfm2024", "falcon_h1_2024", "granite_2024", "nazario2006phishing"
]

def update_entry(block):
    # match key
    m = re.search(r'@\w+\{([^,]+),', block)
    if not m:
        return block
    key = m.group(1).strip()
    
    # Check if url addition is mapped
    if key in url_additions:
        url_val = url_additions[key]
        if 'url =' not in block and 'url=' not in block:
            # insert before the closing brace
            block = re.sub(r'(\n|\r\n)?\}$', f',\n  url = {{{url_val}}}\n}}', block.strip())
            
    if key in misc_entries_with_url or key in url_additions:
        if 'note =' not in block and 'note=' not in block:
            block = re.sub(r'(\n|\r\n)?\}$', ',\n  note = {Accessed: 2025-10-10}\n}', block.strip())
            
    return block

# Split into entries
entries = re.split(r'\n(?=@)', content)
updated_entries = [update_entry(e) for e in entries]

new_content = '\n\n'.join(updated_entries)

with open(bib_path, 'w', encoding='utf-8') as f:
    f.write(new_content)

print(f"Updated {len(url_additions)} entries in thesis.bib successfully.")

import re

filepath = r"c:\Users\nesil.bor\Desktop\Folders\master\thesis\code\scratch\all_hyphenated_check.txt"

with open(filepath, 'r', encoding='utf-8') as f:
    content = f.read()

# Find all blocks of the form "=== TERM (occurs N times) ==="
blocks = re.findall(r"=== ([^=]+) \(occurs (\d+) times\) ===\n(.*?)\n\n", content, re.DOTALL)

# Let's print the terms to evaluate them.
# We will classify them so we can review only the ones that might be suspicious.
suspicious_terms = []

model_pattern = re.compile(r"^(Llama|Qwen|Gemma|Granite|Falcon|SmolLM|ELECTRA|Kumru|BERT|RoBERTa|DeBERTa|GPT|T5|XLM|SSM|LFM|OLTA|MeAJOR|SindBERT|TabiBERT|mmBERT|Bonsai|BitNet|distil|NF4|BOS|DKIM|SPF|VRAM|NPU|IoT|F1|XAI|URL|CEUR|IVUS)", re.IGNORECASE)
number_pattern = re.compile(r"^[0-9]+-[0-9]+|^[0-9]+-bit|^[0-9]+-model|^[0-9]+x|^[0-9]+-hour|^[0-9]+[a-zA-Z]", re.IGNORECASE)

# Standard compound adjectives that are definitely correct
standard_adjectives = {
    "encoder-only", "decoder-only", "real-time", "real-world", "low-resource",
    "resource-constrained", "domain-specific", "parameter-efficient", "privacy-preserving",
    "consumer-grade", "large-scale", "high-quality", "self-attention", "black-box",
    "chain-of-thought", "zero-shot", "few-shot", "context-aware", "cross-lingual",
    "bilingual", "multi-head", "trade-offs", "trade-off", "cross-paradigm", "state-of-the-art",
    "fine-tuning", "fine-tuned", "instruction-following", "instruction-tuned", "low-rank",
    "attention-sink", "non-deception", "non-printable", "non-English", "non-transformer",
    "non-textual", "hardware-efficient", "hardware-centric", "dual-layer", "cloud-based",
    "cross-entropy", "zero-day", "out-of-domain", "user-centric", "decision-making",
    "text-length", "next-token", "on-device", "open-source", "open-ended", "well-established",
    "high-fidelity", "highly-curated", "multi-byte", "multibyte-aware", "long-context",
    "long-range", "long-running", "short-term", "word-level", "byte-level", "token-level",
    "character-level", "high-accuracy", "low-latency", "high-volume", "high-throughput",
    "low-vram", "high-urgency", "multilingual-focused", "threat-detection", "class-distribution",
    "sequence-classification", "false-positive", "false-positives", "false-negative", "false-negatives",
    "high-performance", "multi-layer", "vector-based"
}

for term, count, details in blocks:
    term_clean = term.strip()
    # Check if it matches model pattern or number pattern or is a standard adjective
    if model_pattern.search(term_clean):
        continue
    if number_pattern.search(term_clean):
        continue
    if term_clean.lower() in standard_adjectives:
        continue
    
    # Otherwise, it might be suspicious. Let's record it!
    suspicious_terms.append((term_clean, count, details))

# Save results to a file
output_path = r"c:\Users\nesil.bor\Desktop\Folders\master\thesis\code\scratch\suspicious_hyphenated_check.txt"
with open(output_path, 'w', encoding='utf-8') as out_f:
    out_f.write(f"Found {len(suspicious_terms)} potentially interesting or suspicious terms to audit:\n\n")
    for term, count, details in suspicious_terms:
        out_f.write(f"=== {term} ({count} occurrences) ===\n")
        out_f.write(details + "\n\n")

print(f"Written suspicious report to {output_path}")

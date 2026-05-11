from transformers import AutoTokenizer

tokenizer = AutoTokenizer.from_pretrained("unsloth/Llama-3.2-1B-Instruct")
text = "şğüöç"
ids = tokenizer.encode(text, add_special_tokens=False)
tokens = tokenizer.convert_ids_to_tokens(ids)

print(f"Text: {text}")
print(f"IDs: {ids}")
print(f"Tokens: {tokens}")

for i, t in zip(ids, tokens):
    decoded = tokenizer.decode([i])
    print(f"ID {i} -> Token: {t} -> Decoded: {decoded}")

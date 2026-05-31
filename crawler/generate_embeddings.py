# -*- coding: utf-8 -*-
import sys, io, json, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from sentence_transformers import SentenceTransformer

# Load items
with open("final_full_20260529_023042.json", "r", encoding="utf-8") as f:
    data = json.load(f)

items = data["items"]
print("Loading items: %d" % len(items))

# Add item_id if missing (e.g., loading from old format)
if "item_id" not in items[0]:
    source_counter = {}
    for item in items:
        src = item.get("source", "unknown").upper()
        source_counter[src] = source_counter.get(src, 0) + 1
        item["item_id"] = "%s_%03d" % (src, source_counter[src])
    # Also add text field if missing
    if "text" not in items[0]:
        for item in items:
            parts = [
                item.get("title", ""),
                item.get("description", ""),
                item.get("category", ""),
            ]
            item["text"] = " | ".join(p for p in parts if p)

# Load model (384-dim vectors)
print("Loading all-MiniLM-L6-v2...")
model = SentenceTransformer("all-MiniLM-L6-v2")
print("Model dim: %d" % model.get_sentence_embedding_dimension())

# Build texts from the combined "text" field (fallback: build on the fly)
texts = []
for item in items:
    t = item.get("text")
    if not t:
        parts = [
            item.get("title", ""),
            item.get("description", ""),
            item.get("category", ""),
        ]
        t = " | ".join(p for p in parts if p)
    texts.append(t)

# Encode in batches to avoid OOM
batch_size = 64
all_embeddings = []
for i in range(0, len(texts), batch_size):
    batch = texts[i:i+batch_size]
    emb = model.encode(batch, show_progress_bar=True, normalize_embeddings=True)
    all_embeddings.extend(emb.tolist())
    print("  encoded %d/%d" % (min(i+batch_size, len(texts)), len(texts)))

# Store back
for item, vec in zip(items, all_embeddings):
    item["embedding"] = vec

# Save to new file (with embeddings ~ 5-10 MB extra)
out_path = "final_full_with_embeddings.json"
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)
print("Saved to %s" % out_path)

# Stats
print()
print("=== Sample ===")
item = items[0]
print("Item: %s" % item.get("item_id", "N/A"))
print("Text[:100]: %s" % item.get("text","")[:100])
print("Embedding[:5]: %s" % str(item["embedding"][:5]))
print("Embedding dim: %d" % len(item["embedding"]))
print("Embedding range: [%.4f, %.4f]" % (min(item["embedding"]), max(item["embedding"])))

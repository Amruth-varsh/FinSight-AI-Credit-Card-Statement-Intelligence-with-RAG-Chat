"""Quick script to rebuild the FAISS index with updated chunks."""
import sys
sys.path.insert(0, '.')
from rag.chunker import JSONChunker
from rag.embedder import Embedder

chunker = JSONChunker()
chunks = chunker.load_all_data()
print(f"Total chunks: {len(chunks)}")

# Show reward-related chunks
reward_chunks = [c for c in chunks if 'reward' in c.lower()]
print(f"Reward chunks found: {len(reward_chunks)}")
for c in reward_chunks:
    print(f"  -> {c}")

embedder = Embedder()
embedder.build_index(chunks)
print("Done! Index rebuilt successfully.")

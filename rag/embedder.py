import json
import os
import faiss
import numpy as np
import logging
from pathlib import Path
from sentence_transformers import SentenceTransformer

# Silence SentenceTransformer and Transformers logging
logging.getLogger("sentence_transformers").setLevel(logging.ERROR)
logging.getLogger("transformers").setLevel(logging.ERROR)

# Silence HuggingFace Hub progress bars
os.environ["HF_HUB_DISABLE_PROGRESS_BARS"] = "1"

class Embedder:
    def __init__(self, index_dir="rag/index"):
        self.index_dir = Path(index_dir)
        self.index_dir.mkdir(parents=True, exist_ok=True)
        self.index_path = self.index_dir / "index.faiss"
        self.chunks_path = self.index_dir / "chunks.json"
        
        # Load the model locally
        self.model = SentenceTransformer("all-MiniLM-L6-v2")
        self.index = None
        self.chunks = []

    def build_index(self, chunks):
        """
        Embeds chunks and builds a FAISS index.
        """
        if not chunks:
            print("No chunks provided to index.")
            return
            
        self.chunks = chunks
        print(f"Embedding {len(chunks)} chunks...")
        embeddings = self.model.encode(chunks, convert_to_numpy=True)
        
        dimension = embeddings.shape[1]
        self.index = faiss.IndexFlatL2(dimension)
        self.index.add(embeddings.astype('float32'))
        
        self.save_index()
        print("Index built and saved successfully.")

    def save_index(self):
        faiss.write_index(self.index, str(self.index_path))
        with open(self.chunks_path, 'w', encoding='utf-8') as f:
            json.dump(self.chunks, f, indent=2, ensure_ascii=False)

    def load_index(self):
        if self.index_path.exists() and self.chunks_path.exists():
            self.index = faiss.read_index(str(self.index_path))
            with open(self.chunks_path, 'r', encoding='utf-8') as f:
                self.chunks = json.load(f)
            return True
        return False

    def get_embedding(self, text):
        return self.model.encode([text], convert_to_numpy=True).astype('float32')

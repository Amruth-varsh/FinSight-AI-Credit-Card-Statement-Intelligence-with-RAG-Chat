class Retriever:
    def __init__(self, embedder):
        self.embedder = embedder

    def retrieve(self, query, top_k=10):
        if self.embedder.index is None:
            print("Index not loaded.")
            return []
            
        query_vector = self.embedder.get_embedding(query)
        distances, indices = self.embedder.index.search(query_vector, top_k)
        
        results = []
        for idx in indices[0]:
            if idx != -1 and idx < len(self.embedder.chunks):
                results.append(self.embedder.chunks[idx])
                
        return results

"""
chat.py — Interactive RAG-based chat assistant for credit card statements.

Reads parsed JSON data from outputs/, builds a FAISS index, and answers
user questions using retrieval-augmented generation via Groq.
"""

import sys
from rag.chunker import JSONChunker
from rag.embedder import Embedder
from rag.retriever import Retriever
from rag.chat_engine import ChatEngine

# Ensure UTF-8 output on Windows
if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except AttributeError:
        pass


def main():
    embedder = Embedder()
    chunker = JSONChunker()

    # Always rebuild the index to keep it in sync with source data
    print("Indexing data. This might take a moment...")
    chunks = chunker.load_all_data()
    if not chunks:
        print("No data found in outputs/ to index. Please run main.py first.")
        return
    embedder.build_index(chunks)
    print("\nIndexing complete! You can now chat with your statement data.")

    retriever = Retriever(embedder)
    chat_engine = ChatEngine()

    print("\n" + "=" * 45)
    print("  Credit Card Statement Chat Assistant  ")
    print("=" * 45)
    print("Type your question below. Type 'exit' or 'quit' to end.")

    while True:
        try:
            query = input("\nYou: ").strip()

            if query.lower() in ('exit', 'quit'):
                print("Goodbye!")
                break

            if not query:
                continue

            # RAG Pipeline: Retrieve → Generate → Answer
            context = retriever.retrieve(query, top_k=10)
            answer = chat_engine.get_answer(query, context)
            print(f"Assistant: {answer}")

        except KeyboardInterrupt:
            print("\nGoodbye!")
            break
        except Exception as e:
            print(f"Assistant: I encountered an error: {e}")
            print("You can try asking another question.")


if __name__ == "__main__":
    main()

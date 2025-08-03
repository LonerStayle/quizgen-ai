from indexing.pdf_loader import load_pdfs_to_docs
from indexing.chunker import chunk_docs
from indexing.vectorstore_builder import build_vectorstore

if __name__ == "__main__" and False:
    docs = load_pdfs_to_docs("data")
    chunks = chunk_docs(docs)
    build_vectorstore(chunks, persist_dir=".faiss")


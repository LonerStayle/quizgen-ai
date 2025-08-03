from langchain_community.vectorstores import FAISS
from langchain.embeddings import HuggingFaceEmbeddings

def build_vectorstore(chunks, persist_dir = ".faiss"):
    embedding_model = HuggingFaceEmbeddings(
        model_name="BAAI/bge-m3",
        model_kwargs={"device": "cuda"}, 
        encode_kwargs={"normalize_embeddings": True}
    )
    vs = FAISS.from_documents(chunks,embedding_model)
    vs.save_local(persist_dir)
    return vs 
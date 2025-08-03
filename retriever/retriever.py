from langchain_community.vectorstores import FAISS
from langchain.embeddings import HuggingFaceEmbeddings

def get_retriever(persist_dir=".faiss", k=6):
    embedding_model = HuggingFaceEmbeddings(
        model_name="BAAI/bge-m3",
        model_kwargs={"device": "cpu"},   # 자동 디바이스 선택
        encode_kwargs={"normalize_embeddings": True}
    )

    vs = FAISS.load_local(
        persist_dir,
        embeddings = embedding_model,
        allow_dangerous_deserialization=True  # FAISS 저장된 경우 필수
    )
    return vs.as_retriever(search_kwargs={"k": k})



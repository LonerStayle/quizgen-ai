import re
from langchain.docstore.document import Document

def chunk_docs(docs):
    documents = []
    for doc in docs:
        full_text = doc.page_content
        
        chunks = re.split(r'\n?(?=\d{1,2}\.\s*)', full_text)
        chunks = [c.strip() for c in chunks if c.strip()]
        
        # 각각의 chunk를 Document로 만들고 리스트로 확장
        documents.extend(
            Document(
                page_content=chunk,
                metadata={**doc.metadata, "question_number": i+1}
            )
            for i, chunk in enumerate(chunks)
        )

    return documents
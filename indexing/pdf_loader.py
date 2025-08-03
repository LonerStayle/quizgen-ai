from pypdf import PdfReader
from langchain.docstore.document import Document
import os,glob

def load_pdfs_to_docs(pdf_dir="data"):
    docs = []
    print("시작")
    for i, path in enumerate(glob.glob(os.path.join(pdf_dir, "*.pdf"))):
        print(f"{i+1}번째 pdf 변환중")
        pdf = PdfReader(path)
        for j, page in enumerate(pdf.pages):
            text = page.extract_text() or ""
            meta = {"source": os.path.basename(path),"page": j+1}
            docs.append(Document(page_content=text, metadata = meta))
        print(f"{i+1}번째 pdf 변환 완료")
    
    return docs 
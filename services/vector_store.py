from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings

embeddings = HuggingFaceEmbeddings()

vector_store = FAISS.from_texts(["initial"], embeddings)

def add_memory(text):
    vector_store.add_texts([text])

def retrieve_memory(query):
    docs = vector_store.similarity_search(query, k=3)
    return [d.page_content for d in docs]
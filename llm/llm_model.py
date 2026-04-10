from langchain_groq import ChatGroq
from config import MODEL_NAME

llm = ChatGroq(
    model=MODEL_NAME,
    temperature=0
)

def call_llm(prompt: str) -> str:
    response = llm.invoke(prompt)
    return response.content
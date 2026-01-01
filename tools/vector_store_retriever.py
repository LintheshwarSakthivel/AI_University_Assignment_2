from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from constants import constants

def query_vectorstore(query: str) -> str:
    """
    Queries the vector store for a given query and returns the most relevant document content.
    """
    embeddings = HuggingFaceEmbeddings(model_name=constants.EMBEDDING_MODEL_NAME)
    vectordb = Chroma(persist_directory="vectorstore", embedding_function=embeddings)
    retriever = vectordb.as_retriever(search_kwargs={"k": 3})
    docs = retriever.invoke(query)
    if docs:
        return "\n\n".join([doc.page_content for doc in docs])
    return constants.NO_DOCUMENTS_FOUND_MESSAGE
   
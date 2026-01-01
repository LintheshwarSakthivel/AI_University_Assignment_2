from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from constants import constants
from app.logging_config import logger

def build_vectorstore(documents, directory: str):
    """
    Builds a Chroma vector store from a list of documents.
    It splits the documents into chunks, generates embeddings, and persists the
    vector store to the specified directory.
    """
    if not documents:
        logger.warning("No documents provided to build_vectorstore. Aborting.")
        return None

    try:
        logger.info("Splitting %d documents into chunks...", len(documents))
        splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
        chunks = splitter.split_documents(documents)
        logger.info("Created %d chunks.", len(chunks))

        logger.info("Initializing embedding model: %s", constants.EMBEDDING_MODEL_NAME)
        embeddings = HuggingFaceEmbeddings(model_name=constants.EMBEDDING_MODEL_NAME)

        logger.info("Creating and persisting vector store to directory: %s", directory)
        vectordb = Chroma.from_documents(chunks, embeddings, persist_directory=directory)
        logger.info("Vector store creation complete.")
        return vectordb
    except Exception as e:
        logger.critical("Failed to build vector store: %s", e, exc_info=True)
        return None
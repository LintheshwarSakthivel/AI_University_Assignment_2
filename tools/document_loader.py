import glob
import os
from langchain_community.document_loaders import PyMuPDFLoader, UnstructuredPDFLoader
from app.logging_config import logger

def load_pdf_documents(pdf_directory:str):
    """
    Loads all PDF documents from a specified directory.
    It tries to use the fast PyMuPDFLoader first and falls back to the more robust
    UnstructuredPDFLoader if that fails.
    """
    logger.info("Searching for PDF files in directory: %s", pdf_directory)
    file_path = glob.glob(os.path.join(pdf_directory, "*.pdf"))
    if not file_path:
        logger.warning("No PDF files found in directory: %s", pdf_directory)
        return []
        
    documents = []
    for path in file_path:
        try:
            logger.info("Loading document with PyMuPDFLoader: %s", path)
            loader = PyMuPDFLoader(path)
            docs = loader.load()
            documents.extend(docs)
        except Exception as e:
            logger.warning("PyMuPDFLoader failed for %s with error: %s. Falling back to UnstructuredPDFLoader.", path, e)
            try:
                loader = UnstructuredPDFLoader(path)
                docs = loader.load()
                documents.extend(docs)
            except Exception as e2:
                logger.error("Failed to load document %s with any loader: %s", path, e2)

    logger.info("Successfully loaded %d documents.", len(documents))
    return documents
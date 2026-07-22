import uuid
import os

from tempfile import NamedTemporaryFile
from typing import List

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter 


from .vector_store import build_vector_store

def split_documents(docs: List[Document]) -> List[Document]:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=150
    )
    return splitter.split_documents(docs)

def prepare_transcript(transcript: str, video_id: str) -> List[Document]:
    """
    Prepares the transcript for ingestion by creating a Document object.

    """
    document = Document(
        page_content=transcript,
        metadata={
            "video_id": video_id
        }
    )
    
    chunks = split_documents([document])
    doc_id = str(uuid.uuid4())
    
    for i, chunk in enumerate(chunks):
        chunk.metadata["chunk"] = i
        chunk.metadata["doc_id"] = doc_id
        
    build_vector_store(
        doc_id=doc_id,
        chunks=chunks
    )
        
    return chunks, doc_id



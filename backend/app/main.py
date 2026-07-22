from dotenv import load_dotenv
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from youtube_transcript_api import YouTubeTranscriptApi

from .rag import build_rag_chain

from .config import settings
from .youtube_loader import load_transcript
from .ingest import prepare_transcript

load_dotenv()

app = FastAPI(
    title="PDF RAG API",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class YoutubeRequest(BaseModel):
    url: str
    
class ChatRequest(BaseModel):
    doc_id: str
    question: str
    
    

@app.get("/")
def root():
    return {"status": "success", "message": "Welcome to the YouTube Transcript RAG API!"}

@app.get("/health")
def health():
    return {"status": "success", "message": "API is healthy."}

@app.post("/get_transcript")
def get_transcript(request: YoutubeRequest):
    
    transcript_data = load_transcript(request.url)
    print("transcript_data=================>", transcript_data )
    
    chunks, doc_id = prepare_transcript(
        transcript=transcript_data["transcript"], 
        video_id=transcript_data["video_id"]
    )
    
    return {
        "status": "success",
        "video_transcript_id": doc_id, 
        "video_id": transcript_data["video_id"], 
        "total_chunks": len(chunks),
        "chunks": [
            {
                "chunk": chunk.metadata["chunk"],
                "characters": len(chunk.page_content),
            }
            for chunk in chunks
        ],
        "message": "Transcript ingested successfully."
        }

@app.post("/chat")
def chat(request: ChatRequest):
    try:
        rag_chain = build_rag_chain(request.doc_id)
        response = rag_chain.invoke({"input": request.question})
        return {"answer": response["answer"]}
    
    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=str(e),
        )
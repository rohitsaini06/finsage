from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional, List

from app.database import get_db, Document
from app.services.lmstudio_service import LMStudioService
from app.services.pathway_service import PathwayService
from app.services.document_processor import DocumentProcessor

router = APIRouter()
lm_service = LMStudioService()
pathway_service = PathwayService()
processor = DocumentProcessor()


class QueryRequest(BaseModel):
    query: str
    document_ids: Optional[List[int]] = None  # If None, search all documents


@router.post("/query")
async def query_documents(request: QueryRequest, db: Session = Depends(get_db)):
    """Query documents using RAG and return structured JSON"""
    
    try:
        # Get relevant documents
        if request.document_ids:
            documents = db.query(Document).filter(Document.id.in_(request.document_ids)).all()
        else:
            documents = db.query(Document).filter(Document.status == "completed").all()
        
        if not documents:
            raise HTTPException(status_code=404, detail="No documents found")
        
        # Build context from documents
        contexts = []
        for doc in documents:
            try:
                text = await processor.extract_text(doc.file_path, doc.file_type)
                # Truncate to reasonable size
                contexts.append({
                    "document_id": doc.id,
                    "filename": doc.filename,
                    "content": text[:5000]  # Limit context size
                })
            except Exception as e:
                continue
        
        if not contexts:
            raise HTTPException(status_code=500, detail="Could not extract document content")
        
        # Use Pathway RAG for better retrieval (if available)
        # For now, use all context
        context_text = "\n\n".join([
            f"Document: {ctx['filename']} (ID: {ctx['document_id']})\n{ctx['content']}"
            for ctx in contexts
        ])
        
        # Query using LM Studio with context
        result = lm_service.query_documents(request.query, context_text)
        
        # Add source document information
        result["source_documents"] = [
            {"id": ctx["document_id"], "filename": ctx["filename"]}
            for ctx in contexts
        ]
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Query error: {str(e)}")


@router.get("/query/examples")
async def get_example_queries():
    """Get example queries for the UI"""
    return {
        "examples": [
            "What are the main financial risks identified?",
            "What is the total revenue mentioned?",
            "Are there any compliance issues?",
            "What are the key financial metrics?",
            "Summarize the liquidity position",
            "What debt obligations are mentioned?"
        ]
    }


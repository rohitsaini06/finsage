from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Optional

from app.database import get_db, Document

router = APIRouter()


@router.get("/documents")
async def get_documents(
    skip: int = 0,
    limit: int = 100,
    status: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Get all documents"""
    query = db.query(Document)
    
    if status:
        query = query.filter(Document.status == status)
    
    documents = query.order_by(Document.upload_date.desc()).offset(skip).limit(limit).all()
    
    return {
        "documents": [
            {
                "id": d.id,
                "filename": d.filename,
                "file_path": d.file_path,
                "file_type": d.file_type,
                "upload_date": d.upload_date.isoformat(),
                "status": d.status,
                "metadata": d.meta_data
            }
            for d in documents
        ],
        "total": query.count()
    }


@router.get("/documents/{document_id}")
async def get_document(document_id: int, db: Session = Depends(get_db)):
    """Get a specific document"""
    document = db.query(Document).filter(Document.id == document_id).first()
    
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    
    return {
        "id": document.id,
        "filename": document.filename,
        "file_path": document.file_path,
        "file_type": document.file_type,
        "upload_date": document.upload_date.isoformat(),
        "status": document.status,
        "metadata": document.meta_data
    }


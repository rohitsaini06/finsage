from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional, List

from app.database import get_db, Document, Analysis
from app.services.lmstudio_service import LMStudioService
from app.services.document_processor import DocumentProcessor
from app.websocket_manager import manager

router = APIRouter()
lm_service = LMStudioService()
processor = DocumentProcessor()


class AnalyzeRequest(BaseModel):
    document_id: int
    analysis_type: Optional[str] = "risk"  # risk, compliance, summary


@router.post("/analyze")
async def analyze_document(
    request: AnalyzeRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """Analyze a financial document using LM Studio LLM"""
    
    try:
        # Get document
        document = db.query(Document).filter(Document.id == request.document_id).first()
        if not document:
            raise HTTPException(status_code=404, detail="Document not found")
        
        print(f"🔍 Starting {request.analysis_type} analysis for document {request.document_id}")
        
        # Extract text if not already done
        document_text = await processor.extract_text(document.file_path, document.file_type)
        
        # Analyze using LM Studio
        analysis_result = lm_service.analyze_document(
            document_text,
            request.analysis_type
        )
        
        print(f"✅ Analysis complete, saving to database...")
        
        # Save analysis to database
        confidence = analysis_result.get("confidence", 0.7)
        
        db_analysis = Analysis(
            document_id=document.id,
            analysis_type=request.analysis_type,
            content=str(analysis_result),
            confidence_score=confidence,
            meta_data=analysis_result
        )
        db.add(db_analysis)
        
        # Update document status
        document.status = "completed"
        db.commit()
        
        print(f"✅ Analysis saved successfully")
        
        # Notify via WebSocket
        await manager.broadcast({
            "type": "analysis_completed",
            "document_id": document.id,
            "analysis_type": request.analysis_type,
            "confidence": confidence
        })
        
        return {
            "document_id": document.id,
            "analysis_type": request.analysis_type,
            "result": analysis_result,
            "confidence": confidence
        }
        
    except HTTPException:
        raise
    except Exception as e:
        error_msg = str(e)
        print(f"❌ Analysis error: {error_msg}")
        raise HTTPException(status_code=500, detail=f"Analysis error: {error_msg}")


@router.get("/analyze/{document_id}")
async def get_analyses(document_id: int, db: Session = Depends(get_db)):
    """Get all analyses for a document"""
    try:
        analyses = db.query(Analysis).filter(Analysis.document_id == document_id).all()
        
        return {
            "document_id": document_id,
            "analyses": [
                {
                    "id": a.id,
                    "type": a.analysis_type,
                    "content": a.content,
                    "confidence": a.confidence_score,
                    "created_at": a.created_at.isoformat(),
                    "metadata": a.meta_data
                }
                for a in analyses
            ]
        }
    except Exception as e:
        print(f"❌ Error fetching analyses: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error fetching analyses: {str(e)}")


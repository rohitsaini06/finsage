from fastapi import APIRouter, UploadFile, File, HTTPException, Depends, BackgroundTasks
from sqlalchemy.orm import Session
from typing import Optional
import os
from datetime import datetime

from app.database import get_db, Document
from app.services.document_processor import DocumentProcessor
from app.services.pathway_service import PathwayService
from app.services.lmstudio_service import LMStudioService
from app.websocket_manager import manager

router = APIRouter()
processor = DocumentProcessor()
pathway_service = PathwayService()
lm_service = LMStudioService()


@router.post("/upload")
async def upload_file(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """Upload a financial document (PDF, Excel, CSV)"""
    
    # Validate file type
    allowed_types = [
        "application/pdf",
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        "application/vnd.ms-excel",
        "text/csv"
    ]
    
    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=400,
            detail=f"File type {file.content_type} not supported. Allowed types: PDF, Excel, CSV"
        )
    
    try:
        # Save file
        filename = f"{datetime.now().timestamp()}_{file.filename}"
        file_path = await processor.save_uploaded_file(file, filename)
        
        # Extract text
        document_text = await processor.extract_text(file_path, file.content_type)
        
        # Validate that text was extracted
        if not document_text or len(document_text.strip()) == 0:
            raise HTTPException(
                status_code=400,
                detail="Could not extract text from the uploaded file. The file might be empty or corrupted."
            )
        
        print(f"✅ Extracted {len(document_text)} characters from {file.filename}")
        
        # Create database record
        db_document = Document(
            filename=file.filename,
            file_path=file_path,
            file_type=file.content_type,
            status="processing",
            meta_data=processor.get_file_metadata(file_path)
        )
        db.add(db_document)
        db.commit()
        db.refresh(db_document)
        
        # Add to Pathway for monitoring
        pathway_service.add_document(
            file_path=file_path,
            filename=file.filename,
            content=document_text[:5000],  # Sample for Pathway
            file_type=file.content_type
        )
        
        # Notify via WebSocket
        await manager.broadcast({
            "type": "document_uploaded",
            "document_id": db_document.id,
            "filename": file.filename,
            "status": "processing"
        })
        
        # Process in background - trigger automatic analysis
        # Pass more text (increase from 10000 to 50000 or full text)
        background_tasks.add_task(
            process_document_background,
            db_document.id,
            document_text  # Pass full text, let the service decide how much to use
        )
        
        return {
            "document_id": db_document.id,
            "filename": file.filename,
            "status": "processing",
            "message": "File uploaded successfully. Analysis in progress."
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Upload error: {str(e)}")


def process_document_background(document_id: int, document_text: str):
    """Background task to process document"""
    import asyncio
    from app.database import SessionLocal, Analysis, Alert
    
    # Automatically trigger risk analysis
    try:
        db = SessionLocal()
        
        # Validate document text
        if not document_text or len(document_text.strip()) == 0:
            print(f"⚠️  Document {document_id} has no text content, skipping analysis")
            document = db.query(Document).filter(Document.id == document_id).first()
            if document:
                document.status = "failed"
            db.commit()
            db.close()
            return
        
        # Use reasonable amount of text (50000 chars should fit in most contexts)
        # DeepSeek R1 can handle larger contexts
        text_to_analyze = document_text[:50000] if len(document_text) > 50000 else document_text
        print(f"📄 Analyzing document {document_id} with {len(text_to_analyze)} characters")
        
        # Call LM Studio analysis
        analysis_result = lm_service.analyze_document(text_to_analyze, "risk")
        
        # Update document analysis
        db_analysis = Analysis(
            document_id=document_id,
            analysis_type="risk",
            content=str(analysis_result),
            confidence_score=analysis_result.get("confidence", 0.7),
            meta_data=analysis_result
        )
        db.add(db_analysis)
        
        # Update document status
        document = db.query(Document).filter(Document.id == document_id).first()
        if document:
            document.status = "completed"
        
        db.commit()
        
        # Generate alerts from analysis metadata
        metadata = analysis_result if isinstance(analysis_result, dict) else {}
        risk_factors = metadata.get("risk_factors", [])
        
        for risk in risk_factors:
            if isinstance(risk, dict):
                severity = risk.get("severity", "medium").lower()
                message = risk.get("description", risk.get("risk", "Risk identified"))
                confidence = risk.get("confidence", analysis_result.get("confidence", 0.7))
                
                alert = Alert(
                    document_id=document_id,
                    alert_type="risk",
                    severity=severity,
                    message=message,
                    confidence=confidence
                )
                db.add(alert)
        
        db.commit()
        
        # Notify via WebSocket (run async function in sync context)
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(manager.broadcast({
            "type": "analysis_completed",
            "document_id": document_id,
            "analysis_type": "risk",
            "confidence": analysis_result.get("confidence", 0.7)
        }))
        loop.close()
        
        db.close()
    except Exception as e:
        print(f"Background processing error: {str(e)}")
        db = SessionLocal()
        document = db.query(Document).filter(Document.id == document_id).first()
        if document:
            document.status = "failed"
        db.commit()
        db.close()


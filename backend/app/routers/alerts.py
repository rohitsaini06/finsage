from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from typing import Optional, List
from datetime import datetime

from app.database import get_db, Alert, Document, Analysis
from app.websocket_manager import manager

router = APIRouter()


@router.get("/alerts")
async def get_alerts(
    document_id: Optional[int] = None,
    severity: Optional[str] = None,
    resolved: Optional[bool] = None,
    db: Session = Depends(get_db)
):
    """Get real-time risk flags and confidence scores"""
    
    query = db.query(Alert)
    
    if document_id:
        query = query.filter(Alert.document_id == document_id)
    
    if severity:
        query = query.filter(Alert.severity == severity)
    
    if resolved is not None:
        query = query.filter(Alert.resolved == str(resolved).lower())
    
    alerts = query.order_by(Alert.created_at.desc()).all()
    
    return {
        "alerts": [
            {
                "id": a.id,
                "document_id": a.document_id,
                "type": a.alert_type,
                "severity": a.severity,
                "message": a.message,
                "confidence": a.confidence,
                "created_at": a.created_at.isoformat(),
                "resolved": a.resolved == "true"
            }
            for a in alerts
        ],
        "count": len(alerts),
        "critical_count": len([a for a in alerts if a.severity == "critical"]),
        "high_count": len([a for a in alerts if a.severity == "high"])
    }


@router.post("/alerts/generate")
async def generate_alerts_from_analysis(
    document_id: int,
    db: Session = Depends(get_db)
):
    """Generate alerts from document analyses"""
    
    document = db.query(Document).filter(Document.id == document_id).first()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    
    analyses = db.query(Analysis).filter(
        Analysis.document_id == document_id,
        Analysis.analysis_type == "risk"
    ).all()
    
    alerts_created = []
    
    for analysis in analyses:
        try:
            metadata = analysis.meta_data if isinstance(analysis.meta_data, dict) else {}
            risk_factors = metadata.get("risk_factors", [])
            
            for risk in risk_factors:
                if isinstance(risk, dict):
                    severity = risk.get("severity", "medium").lower()
                    message = risk.get("description", risk.get("risk", "Risk identified"))
                    confidence = risk.get("confidence", analysis.confidence_score)
                    
                    alert = Alert(
                        document_id=document_id,
                        alert_type="risk",
                        severity=severity,
                        message=message,
                        confidence=confidence
                    )
                    db.add(alert)
                    alerts_created.append(alert)
        
        except Exception as e:
            continue
    
    db.commit()
    
    # Notify via WebSocket
    if alerts_created:
        await manager.broadcast({
            "type": "alerts_generated",
            "document_id": document_id,
            "count": len(alerts_created)
        })
    
    return {
        "document_id": document_id,
        "alerts_created": len(alerts_created),
        "message": f"Generated {len(alerts_created)} alerts from analysis"
    }


@router.patch("/alerts/{alert_id}/resolve")
async def resolve_alert(alert_id: int, db: Session = Depends(get_db)):
    """Mark an alert as resolved"""
    alert = db.query(Alert).filter(Alert.id == alert_id).first()
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    
    alert.resolved = "true"
    db.commit()
    
    await manager.broadcast({
        "type": "alert_resolved",
        "alert_id": alert_id
    })
    
    return {"message": "Alert resolved", "alert_id": alert_id}


@router.get("/alerts/stats")
async def get_alert_stats(db: Session = Depends(get_db)):
    """Get alert statistics"""
    alerts = db.query(Alert).all()
    
    stats = {
        "total": len(alerts),
        "resolved": len([a for a in alerts if a.resolved == "true"]),
        "unresolved": len([a for a in alerts if a.resolved != "true"]),
        "by_severity": {
            "critical": len([a for a in alerts if a.severity == "critical"]),
            "high": len([a for a in alerts if a.severity == "high"]),
            "medium": len([a for a in alerts if a.severity == "medium"]),
            "low": len([a for a in alerts if a.severity == "low"])
        },
        "by_type": {}
    }
    
    # Count by type
    for alert in alerts:
        alert_type = alert.alert_type
        stats["by_type"][alert_type] = stats["by_type"].get(alert_type, 0) + 1
    
    return stats


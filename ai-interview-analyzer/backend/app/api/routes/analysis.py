from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.core.database import get_db
from app.models.database import AnalysisResult, Interview
from app.models.schemas import AnalysisResultResponse
# Import heavy processing services lazily inside endpoints to avoid import-time
# failures when optional heavy dependencies (whisper, librosa, opencv) are not
# installed. This allows the API to start for lightweight operations (health,
# listing) while analysis endpoints will import when actually used.

router = APIRouter()


@router.get("/{analysis_id}", response_model=AnalysisResultResponse)
def get_analysis(analysis_id: int, db: Session = Depends(get_db)):
    """Get analysis results by analysis ID"""
    analysis = db.query(AnalysisResult).filter(AnalysisResult.id == analysis_id).first()
    if not analysis:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Analysis result not found"
        )
    return analysis


@router.get("/interview/{interview_id}", response_model=AnalysisResultResponse)
def get_analysis_by_interview(interview_id: str, db: Session = Depends(get_db)):
    """Get analysis results by interview ID"""
    analysis = db.query(AnalysisResult).filter(AnalysisResult.interview_id == interview_id).first()
    if not analysis:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Analysis result not found for this interview"
        )
    return analysis


@router.get("/", response_model=List[AnalysisResultResponse])
def list_analyses(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """List all analysis results"""
    analyses = db.query(AnalysisResult).offset(skip).limit(limit).all()
    return analyses


@router.delete("/{analysis_id}")
def delete_analysis(analysis_id: int, db: Session = Depends(get_db)):
    """Delete an analysis result"""
    analysis = db.query(AnalysisResult).filter(AnalysisResult.id == analysis_id).first()
    if not analysis:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Analysis result not found"
        )
    
    db.delete(analysis)
    db.commit()
    
    return {"message": "Analysis result deleted successfully"}


@router.post("/{session_id}/process")
def process_interview(
    session_id: str,
    db: Session = Depends(get_db)
):
    """Process interview video and generate analysis"""
    # Lazy import to avoid heavy dependency import at startup
    from app.services.analysis_service import InterviewAnalyzer
    analyzer = InterviewAnalyzer()
    
    try:
        result = analyzer.process_interview(session_id, db)
        return result
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.get("/{session_id}/status")
def get_analysis_status(
    session_id: str,
    db: Session = Depends(get_db)
):
    """Get analysis processing status"""
    # Lazy import to avoid heavy dependency import at startup
    from app.services.analysis_service import InterviewAnalyzer
    analyzer = InterviewAnalyzer()

    try:
        status_info = analyzer.get_analysis_status(session_id, db)
        return status_info
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
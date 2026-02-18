from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db, AnalysisResult
from app.models.schemas import AnalysisResultResponse

router = APIRouter()

@router.get("/result/{session_id}", response_model=AnalysisResultResponse)
def get_analysis_result(
    session_id: str,
    db: Session = Depends(get_db)
):
    """
    Get full analysis results by session ID
    
    Args:
        session_id (str): Analysis session ID
        db (Session): Database session
        
    Returns:
        AnalysisResultResponse: Complete analysis data
    """
    result = db.query(AnalysisResult).filter(
        AnalysisResult.session_id == session_id
    ).first()
    
    if not result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Analysis result not found"
        )
    
    return result
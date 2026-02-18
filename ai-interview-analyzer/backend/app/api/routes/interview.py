from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
import uuid
from datetime import datetime

from app.core.database import get_db
from app.models.database import Interview
from app.models.schemas import InterviewCreate, InterviewResponse

router = APIRouter()


@router.post("/start", response_model=InterviewResponse)
def start_interview(interview_data: InterviewCreate, db: Session = Depends(get_db)):
    """Start a new interview session"""
    # Generate unique session ID
    session_id = str(uuid.uuid4())
    
    # Create interview record
    db_interview = Interview(
        id=session_id,
        candidate_name=interview_data.candidate_name,
        position=interview_data.position,
        company=interview_data.company,
        created_at=datetime.utcnow(),
        status="started"
    )
    
    db.add(db_interview)
    db.commit()
    db.refresh(db_interview)
    
    return db_interview


@router.get("/{session_id}", response_model=InterviewResponse)
def get_interview(session_id: str, db: Session = Depends(get_db)):
    """Get interview details by session ID"""
    interview = db.query(Interview).filter(Interview.id == session_id).first()
    if not interview:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Interview session not found"
        )
    return interview


@router.get("/", response_model=List[InterviewResponse])
def list_interviews(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """List all interview sessions"""
    interviews = db.query(Interview).offset(skip).limit(limit).all()
    return interviews


@router.delete("/{session_id}")
def delete_interview(session_id: str, db: Session = Depends(get_db)):
    """Delete an interview session"""
    interview = db.query(Interview).filter(Interview.id == session_id).first()
    if not interview:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Interview session not found"
        )
    
    db.delete(interview)
    db.commit()
    
    return {"message": "Interview session deleted successfully"}
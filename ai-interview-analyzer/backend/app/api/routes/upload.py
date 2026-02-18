from fastapi import APIRouter, File, UploadFile, Form, Depends, HTTPException, status
from sqlalchemy.orm import Session
import os
import uuid
from datetime import datetime

from app.core.database import get_db
from app.core.config import settings
from app.models.database import Interview
from app.models.schemas import InterviewResponse

router = APIRouter()


@router.post("/{session_id}/upload")
async def upload_interview_video(
    session_id: str,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """Upload recorded interview video"""
    # Check if interview session exists
    interview = db.query(Interview).filter(Interview.id == session_id).first()
    if not interview:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Interview session not found"
        )
    
    # Validate file type
    if not file.content_type.startswith('video/'):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File must be a video"
        )
    
    # Create recordings directory if it doesn't exist
    os.makedirs(settings.RECORDINGS_DIR, exist_ok=True)
    
    # Generate unique filename
    file_extension = file.filename.split('.')[-1] if '.' in file.filename else 'mp4'
    filename = f"{session_id}_{uuid.uuid4()}.{file_extension}"
    file_path = os.path.join(settings.RECORDINGS_DIR, filename)
    
    # Save file
    try:
        with open(file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to save file: {str(e)}"
        )
    
    # Update interview record
    interview.video_file_path = file_path
    interview.status = "uploaded"
    interview.updated_at = datetime.utcnow() if hasattr(interview, 'updated_at') else datetime.utcnow()
    
    db.commit()
    db.refresh(interview)
    
    return {
        "message": "Upload successful",
        "file_id": filename,
        "file_path": file_path
    }


@router.post("/{session_id}/analyze")
async def trigger_analysis(
    session_id: str,
    file_id: str = Form(...),
    db: Session = Depends(get_db)
):
    """Trigger analysis processing for uploaded video"""
    # Check if interview session exists
    interview = db.query(Interview).filter(Interview.id == session_id).first()
    if not interview:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Interview session not found"
        )
    
    if not interview.video_file_path:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No video file uploaded for this session"
        )
    
    # In a production environment, this would trigger async processing
    # For now, we'll simulate immediate processing
    job_id = str(uuid.uuid4())
    
    # Update status
    interview.status = "analyzing"
    db.commit()
    
    return {
        "job_id": job_id,
        "status": "processing",
        "message": "Analysis started"
    }
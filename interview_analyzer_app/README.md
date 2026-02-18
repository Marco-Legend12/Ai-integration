# Interview Analyzer API

Production-ready FastAPI application for AI-powered interview analysis.

## Features

- **Video Upload**: Accepts MP4/MOV video files
- **Audio Analysis**: Speech-to-text, WPM, filler word detection
- **Facial Analysis**: Eye contact, face stability, smile detection
- **Confidence Scoring**: Weighted algorithm combining all metrics
- **SQLite Storage**: Persistent results storage
- **REST API**: Clean endpoints with proper validation

## Project Structure

```
interview_analyzer_app/
├── app/
│   ├── main.py              # FastAPI application
│   ├── database.py          # Database configuration and models
│   ├── routers/
│   │   ├── upload.py        # Video upload endpoint
│   │   └── results.py       # Analysis results endpoint
│   ├── services/
│   │   ├── audio_processor.py    # Speech analysis
│   │   ├── video_processor.py    # Facial analysis
│   │   └── analysis_service.py   # Analysis orchestration
│   └── models/
│       └── schemas.py       # Pydantic models
├── uploads/                 # Uploaded video storage
├── requirements.txt         # Python dependencies
└── run.py                  # Application entry point
```

## Quick Start

1. **Install dependencies**:
```bash
pip install -r requirements.txt
```

2. **Install FFmpeg** (required for audio extraction):
```bash
# Windows: Download from https://ffmpeg.org/download.html
# macOS: brew install ffmpeg
# Ubuntu: sudo apt-get install ffmpeg
```

3. **Run the application**:
```bash
python run.py
```

4. **Access the API**:
- API Docs: http://localhost:8000/docs
- Health Check: http://localhost:8000/health

## API Endpoints

### POST /api/v1/upload
Upload video file for analysis.

**Request**: Multipart form with video file
**Response**: 
```json
{
  "session_id": "uuid-string",
  "message": "Analysis completed successfully",
  "video_filename": "original_filename.mp4"
}
```

### GET /api/v1/result/{session_id}
Retrieve complete analysis results.

**Response**:
```json
{
  "id": 1,
  "session_id": "uuid-string",
  "video_filename": "interview.mp4",
  "overall_confidence": 78.5,
  "words_per_minute": 142,
  "total_words": 356,
  "filler_word_count": 8,
  "filler_word_rate": 2.1,
  "average_pause_duration": 1.8,
  "long_pause_count": 3,
  "eye_contact_score": 72.3,
  "face_orientation_stability": 85.1,
  "smile_frequency": 1.2,
  "head_movement_variance": 28.4,
  "raw_transcript": "Full transcript text...",
  "json_feedback": "{...structured feedback...}",
  "created_at": "2024-01-01T10:30:00",
  "updated_at": "2024-01-01T10:30:00"
}
```

## Analysis Components

### Audio Processing
- **Speech-to-Text**: OpenAI Whisper model
- **Words Per Minute**: Automatic calculation
- **Filler Word Detection**: uh, um, like, you know, basically
- **Pause Detection**: >2 second pauses

### Video Processing
- **Face Detection**: OpenCV Haar cascades
- **Eye Contact**: Face centering analysis
- **Head Movement**: Position variance tracking
- **Smile Detection**: Mouth region analysis

### Confidence Scoring
Weighted algorithm combining:
- Speaking pace (20%)
- Filler word control (20%)
- Pause management (15%)
- Eye contact (25%)
- Face stability (10%)
- Smile frequency (10%)

## Environment Variables

```bash
DATABASE_URL=sqlite:///./interview_analyzer.db  # Default
```

## Production Considerations

- **Database**: Replace SQLite with PostgreSQL for production
- **File Storage**: Use cloud storage (S3, Azure Blob) for videos
- **Processing**: Implement async task queues (Celery) for long analyses
- **Authentication**: Add JWT token authentication
- **Rate Limiting**: Implement request rate limiting
- **Monitoring**: Add logging and monitoring
- **CORS**: Configure allowed origins for production

## Dependencies

- **FastAPI**: Web framework
- **SQLAlchemy**: Database ORM
- **OpenCV**: Computer vision
- **Whisper**: Speech recognition
- **Librosa**: Audio processing
- **Uvicorn**: ASGI server
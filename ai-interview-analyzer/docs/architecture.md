# System Architecture Documentation

## Overview

The AI Interview Readiness Analyzer is a full-stack application that analyzes interview performance through video recording, speech analysis, and facial recognition.

## High-Level Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   User Browser  │────│     Nginx       │────│   React Frontend│
│                 │    │   (Reverse      │    │                 │
│                 │    │    Proxy)       │    │                 │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                │
                                ▼
                        ┌─────────────────┐
                        │   FastAPI       │
                        │   Backend       │
                        └─────────────────┘
                                │
        ┌───────────────────────┼───────────────────────┐
        ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│  Audio          │    │  Video          │    │  Confidence     │
│  Processing     │    │  Processing     │    │  Analysis       │
│  (Whisper)      │    │  (OpenCV)       │    │  Engine         │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                │
                                ▼
                        ┌─────────────────┐
                        │   SQLite        │
                        │   Database      │
                        └─────────────────┘
```

## Component Architecture

### 1. Frontend Layer (React)

**Components:**
- `Home.js` - Interview session creation
- `Interview.js` - Video recording interface
- `Results.js` - Analysis results display
- `App.js` - Main application router

**Key Features:**
- MediaRecorder API for video recording
- Real-time camera preview
- Responsive UI with TailwindCSS-inspired styling
- Chart.js for data visualization
- Axios for API communication

**Data Flow:**
```
User Input → Form State → API Call → Backend
Analysis Results ← API Response ← Backend
```

### 2. API Gateway Layer (Nginx)

**Functions:**
- Load balancing
- SSL termination
- Static file serving
- Request routing
- CORS handling

**Configuration:**
- Routes `/` to frontend service
- Routes `/api/` to backend service
- WebSocket proxy for development

### 3. Backend Layer (FastAPI)

**Core Components:**

**API Routes (`app/api/routes/`):**
- `interview.py` - Interview session management
- `analysis.py` - Analysis result retrieval
- `upload.py` - File upload handling

**Services (`app/services/`):**
- `audio_processor.py` - Speech-to-text and audio analysis
- `video_processor.py` - Facial landmark detection and analysis
- `confidence_analyzer.py` - Confidence scoring algorithm
- `analysis_service.py` - Main analysis orchestration

**Models (`app/models/`):**
- `database.py` - SQLAlchemy models
- `schemas.py` - Pydantic validation schemas

**Core (`app/core/`):**
- `config.py` - Application configuration
- `database.py` - Database connection setup

### 4. Processing Pipeline

#### Audio Processing Flow:
```
Video File → FFmpeg Extraction → WAV Audio → Whisper Transcription → 
Analysis Metrics (WPM, Fillers, Pauses) → Database Storage
```

#### Video Processing Flow:
```
Video File → OpenCV Face Detection → Facial Landmark Tracking → 
Confidence Metrics (Eye Contact, Stability, Smile) → Database Storage
```

#### Analysis Composition:
```
Audio Metrics + Video Metrics → Weighted Scoring → 
Confidence Score + Recommendations → JSON Feedback
```

### 5. Data Layer (SQLite)

**Database Schema:**
- `interviews` - Session metadata
- `analysis_results` - Main analysis data
- `filler_words` - Detailed filler word instances
- `pauses` - Detailed pause instances

**Relationships:**
- One-to-one: interviews ↔ analysis_results
- One-to-many: analysis_results → filler_words
- One-to-many: analysis_results → pauses

## Confidence Scoring Algorithm

### Weight Distribution:
- Speech Fluency: 30%
- Filler Words: 20%
- Pauses: 15%
- Eye Contact: 20%
- Face Stability: 10%
- Smile Frequency: 5%

### Scoring Logic:

**Speech Fluency (WPM):**
- 120-160 WPM: 100 points
- 100-120 or 160-180 WPM: 80 points
- Outside ranges: 100 - (abs(WPM - 140) × 2)

**Filler Words:**
- ≤1 per minute: 100 points
- 1-3 per minute: 70 points
- 3-5 per minute: 40 points
- >5 per minute: 100 - (rate × 10)

**Pauses:**
- 0 long pauses: 100 points
- 1-2 long pauses: 80 points
- 3-5 long pauses: 50 points
- >5 long pauses: 100 - (count × 10)

**Eye Contact:**
- Direct percentage from facial analysis

**Face Stability:**
- 100 - (variance × scaling factor)

**Smile Frequency:**
- 0.5-2.0 smiles/minute: 100 points
- 0.1-0.5 or 2.0-3.0: 70 points
- Outside ranges: 50 points

## Data Flow

### Complete Processing Pipeline:

1. **User Records Interview:**
   - Browser → Frontend Recording Component
   - MediaRecorder captures video/audio
   - Video blob sent to backend

2. **File Processing:**
   - Backend saves video file
   - Audio extraction via FFmpeg
   - Audio analysis with Whisper
   - Video analysis with OpenCV

3. **Analysis Execution:**
   - AudioProcessor analyzes speech patterns
   - VideoProcessor analyzes facial metrics
   - ConfidenceAnalyzer calculates weighted score
   - AnalysisComposer generates final results

4. **Results Storage:**
   - Main results in `analysis_results` table
   - Detailed metrics in related tables
   - JSON feedback for frontend consumption

5. **Results Display:**
   - Frontend fetches analysis results
   - Data visualization with Chart.js
   - Detailed metrics display
   - Personalized recommendations

## Scalability Considerations

### Current Architecture (Single Server):
- Suitable for development and small-scale use
- All components on one machine
- SQLite database

### Production Scaling Options:

**Horizontal Scaling:**
- Load balancer for multiple backend instances
- Redis for session storage
- Message queue (Celery) for async processing

**Database Scaling:**
- PostgreSQL instead of SQLite
- Read replicas for analysis queries
- Connection pooling

**Processing Scaling:**
- Dedicated GPU instances for ML processing
- Containerized microservices
- Cloud storage for video files

## Security Considerations

### Current Implementation:
- Basic CORS configuration
- No authentication
- File type validation
- Input sanitization via Pydantic

### Production Enhancements:
- JWT token authentication
- Rate limiting
- Input validation and sanitization
- Secure file upload handling
- HTTPS/SSL encryption
- Database connection security

## Monitoring and Logging

### Current Features:
- Basic error handling
- API request logging via FastAPI

### Production Enhancements:
- Structured logging (JSON format)
- Application performance monitoring
- Database query monitoring
- User activity tracking
- Error tracking and alerting

## Deployment Architecture

### Development:
- Docker Compose with volume mounting
- Hot reload for development
- Separate containers for each service

### Production:
- Kubernetes orchestration
- Cloud deployment (AWS/Azure/GCP)
- CI/CD pipeline
- Automated testing
- Backup and disaster recovery

## Performance Optimization

### Current Optimizations:
- Efficient video processing pipeline
- Caching of analysis results
- Asynchronous processing where possible

### Further Optimizations:
- Video compression before processing
- Parallel processing of audio/video
- Database indexing
- CDN for static assets
- Connection pooling
- Memory-efficient data structures

This architecture provides a solid foundation for a production-ready interview analysis system while remaining simple enough for development and testing.
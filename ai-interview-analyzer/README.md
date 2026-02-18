# AI Interview Readiness Analyzer

A complete production-ready system for analyzing interview performance using AI-powered speech and facial analysis.

## Features

- **Video Recording**: Record mock interview sessions directly in the browser
- **Speech Analysis**: 
  - Speech-to-text transcription using Whisper
  - Words per minute calculation
  - Filler word detection ("uh", "um", "like", etc.)
  - Pause detection (>2 seconds)
- **Facial Analysis**:
  - Eye contact detection
  - Face orientation stability
  - Smile frequency analysis
  - Head movement tracking
- **Confidence Scoring**: Weighted algorithm combining all metrics
- **Detailed Feedback**: Structured JSON results with personalized recommendations

## Technology Stack

**Backend**:
- Python 3.9+
- FastAPI (web framework)
- SQLite (database)
- OpenAI Whisper (speech recognition)
- OpenCV (computer vision)

**Frontend**:
- React 18
- MediaRecorder API (video recording)
- Chart.js (data visualization)
- TailwindCSS-inspired styling

## Quick Start

### Prerequisites
- Docker and Docker Compose
- FFmpeg (for audio processing)

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd ai-interview-analyzer
```

2. Build and start all services:
```bash
docker-compose up --build
```

3. Access the application:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Documentation: http://localhost:8000/docs

### Development Setup (Without Docker)

**Backend**:
```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload
```

**Frontend**:
```bash
cd frontend
npm install
npm start
```

## API Endpoints

### Interview Management
- `POST /api/v1/interview/start` - Start new interview session
- `GET /api/v1/interview/{session_id}` - Get interview details
- `POST /api/v1/interview/{session_id}/upload` - Upload interview video
- `GET /api/v1/interview/` - List all interviews

### Analysis
- `POST /api/v1/analysis/{session_id}/process` - Process interview analysis
- `GET /api/v1/analysis/{session_id}/status` - Get analysis status
- `GET /api/v1/analysis/{analysis_id}` - Get analysis results
- `GET /api/v1/analysis/interview/{interview_id}` - Get analysis by interview

## System Architecture

```
User Interface (React) 
    ↓
Frontend Server (React Dev Server)
    ↓
API Gateway (Nginx)
    ↓
Backend API (FastAPI)
    ↓
Processing Pipeline:
├── Audio Processor (Whisper + Librosa)
├── Video Processor (OpenCV)
├── Confidence Analyzer (Weighted Scoring)
└── Analysis Composer (Results Aggregation)
    ↓
Database (SQLite)
```

## Confidence Scoring Algorithm

The system calculates an overall confidence score (0-100) using weighted metrics:

- **Speech Fluency (30%)**: Words per minute in optimal range (120-160)
- **Filler Words (20%)**: Low filler word rate (<3 per minute)
- **Pauses (15%)**: Minimal long pauses (>2 seconds)
- **Eye Contact (20%)**: High percentage of frontal face time
- **Face Stability (10%)**: Low variance in head pose
- **Smiling (5%)**: Natural smile frequency (0.5-2 smiles/minute)

## Data Storage

All data is stored in SQLite database with the following tables:
- `interviews` - Interview session metadata
- `analysis_results` - Main analysis metrics
- `filler_words` - Detailed filler word instances
- `pauses` - Detailed pause instances

## File Structure

```
ai-interview-analyzer/
├── backend/
│   ├── app/
│   │   ├── api/routes/        # API endpoints
│   │   ├── core/             # Config and database
│   │   ├── models/           # Database models and schemas
│   │   ├── services/         # Business logic
│   │   └── utils/            # Utility functions
│   └── requirements.txt
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── components/       # React components
│   │   ├── pages/           # Page components
│   │   └── services/        # API services
│   └── package.json
├── data/                    # Persistent data storage
├── docker-compose.yml
└── nginx.conf
```

## Testing

The system includes comprehensive test coverage:
- Unit tests for services
- Integration tests for API endpoints
- End-to-end tests for the complete workflow

## Production Deployment

For production deployment:

1. Update environment variables in `docker-compose.yml`
2. Configure SSL/HTTPS
3. Set up proper database backups
4. Configure monitoring and logging
5. Adjust resource limits

## Contributing

1. Fork the repository
2. Create your feature branch
3. Commit your changes
4. Push to the branch
5. Create a new Pull Request

## License

MIT License - see LICENSE file for details.

## Support

For issues and questions, please open an issue on the repository.
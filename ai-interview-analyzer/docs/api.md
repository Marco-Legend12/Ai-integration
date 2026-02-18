# API Documentation

## Overview

The AI Interview Readiness Analyzer API provides endpoints for managing interview sessions and retrieving analysis results.

Base URL: `http://localhost:8000/api/v1`

## Interview Management

### Start New Interview
**POST** `/interview/start`

Start a new interview session.

**Request Body:**
```json
{
  "candidate_name": "string",
  "position": "string",
  "company": "string (optional)"
}
```

**Response:**
```json
{
  "id": "string",
  "candidate_name": "string",
  "position": "string",
  "company": "string",
  "created_at": "datetime",
  "status": "string"
}
```

### Get Interview
**GET** `/interview/{session_id}`

Retrieve interview details by session ID.

**Response:**
```json
{
  "id": "string",
  "candidate_name": "string",
  "position": "string",
  "company": "string",
  "created_at": "datetime",
  "status": "string"
}
```

### List Interviews
**GET** `/interview/`

List all interview sessions.

**Query Parameters:**
- `skip` (integer, optional): Number of records to skip (default: 0)
- `limit` (integer, optional): Maximum number of records to return (default: 100)

**Response:**
```json
[
  {
    "id": "string",
    "candidate_name": "string",
    "position": "string",
    "company": "string",
    "created_at": "datetime",
    "status": "string"
  }
]
```

### Delete Interview
**DELETE** `/interview/{session_id}`

Delete an interview session.

**Response:**
```json
{
  "message": "Interview session deleted successfully"
}
```

### Upload Interview Video
**POST** `/interview/{session_id}/upload`

Upload recorded interview video.

**Form Data:**
- `file`: Video file (required)

**Response:**
```json
{
  "message": "Upload successful",
  "file_id": "string",
  "file_path": "string"
}
```

## Analysis

### Process Interview
**POST** `/analysis/{session_id}/process`

Process interview video and generate analysis.

**Response:**
```json
{
  "id": "integer",
  "interview_id": "string",
  "overall_confidence": "number",
  "words_per_minute": "integer",
  "total_words": "integer",
  "filler_word_count": "integer",
  "filler_word_rate": "number",
  "average_pause_duration": "number",
  "long_pause_count": "integer",
  "eye_contact_score": "number",
  "face_orientation_stability": "number",
  "smile_frequency": "number",
  "head_movement_variance": "number",
  "raw_transcript": "string",
  "json_feedback": "string",
  "created_at": "datetime"
}
```

### Get Analysis Status
**GET** `/analysis/{session_id}/status`

Get analysis processing status.

**Response:**
```json
{
  "session_id": "string",
  "status": "string",
  "analysis_completed": "boolean",
  "analysis_id": "integer"
}
```

### Get Analysis by ID
**GET** `/analysis/{analysis_id}`

Retrieve analysis results by analysis ID.

**Response:**
```json
{
  "id": "integer",
  "interview_id": "string",
  "overall_confidence": "number",
  "words_per_minute": "integer",
  "total_words": "integer",
  "filler_word_count": "integer",
  "filler_word_rate": "number",
  "average_pause_duration": "number",
  "long_pause_count": "integer",
  "eye_contact_score": "number",
  "face_orientation_stability": "number",
  "smile_frequency": "number",
  "head_movement_variance": "number",
  "raw_transcript": "string",
  "json_feedback": "string",
  "created_at": "datetime"
}
```

### Get Analysis by Interview
**GET** `/analysis/interview/{interview_id}`

Retrieve analysis results by interview ID.

**Response:**
```json
{
  "id": "integer",
  "interview_id": "string",
  "overall_confidence": "number",
  "words_per_minute": "integer",
  "total_words": "integer",
  "filler_word_count": "integer",
  "filler_word_rate": "number",
  "average_pause_duration": "number",
  "long_pause_count": "integer",
  "eye_contact_score": "number",
  "face_orientation_stability": "number",
  "smile_frequency": "number",
  "head_movement_variance": "number",
  "raw_transcript": "string",
  "json_feedback": "string",
  "created_at": "datetime"
}
```

### List Analyses
**GET** `/analysis/`

List all analysis results.

**Query Parameters:**
- `skip` (integer, optional): Number of records to skip (default: 0)
- `limit` (integer, optional): Maximum number of records to return (default: 100)

**Response:**
```json
[
  {
    "id": "integer",
    "interview_id": "string",
    "overall_confidence": "number",
    "words_per_minute": "integer",
    "total_words": "integer",
    "filler_word_count": "integer",
    "filler_word_rate": "number",
    "average_pause_duration": "number",
    "long_pause_count": "integer",
    "eye_contact_score": "number",
    "face_orientation_stability": "number",
    "smile_frequency": "number",
    "head_movement_variance": "number",
    "raw_transcript": "string",
    "json_feedback": "string",
    "created_at": "datetime"
  }
]
```

### Delete Analysis
**DELETE** `/analysis/{analysis_id}`

Delete an analysis result.

**Response:**
```json
{
  "message": "Analysis result deleted successfully"
}
```

## Error Responses

All endpoints may return the following error responses:

**400 Bad Request**
```json
{
  "detail": "Error message"
}
```

**404 Not Found**
```json
{
  "detail": "Resource not found"
}
```

**500 Internal Server Error**
```json
{
  "detail": "Internal server error"
}
```

## Authentication

Currently, the API does not require authentication. For production use, JWT token-based authentication should be implemented.

## Rate Limiting

No rate limiting is currently implemented. For production use, consider implementing rate limiting to prevent abuse.

## Data Formats

- **Dates**: ISO 8601 format (YYYY-MM-DDTHH:MM:SS)
- **Numbers**: JSON numbers (integers or floats)
- **Strings**: UTF-8 encoded strings
- **Booleans**: true/false
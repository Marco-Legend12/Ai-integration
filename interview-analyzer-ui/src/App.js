import React, { useState, useRef } from 'react';

const API_BASE_URL = 'http://localhost:8000/api/v1';

function App() {
  const [file, setFile] = useState(null);
  const [isUploading, setIsUploading] = useState(false);
  const [analysisResult, setAnalysisResult] = useState(null);
  const [error, setError] = useState(null);
  const [dragActive, setDragActive] = useState(false);
  const fileInputRef = useRef(null);

  const handleFileChange = (selectedFile) => {
    if (selectedFile && selectedFile.type.startsWith('video/')) {
      setFile(selectedFile);
      setError(null);
    } else {
      setError('Please select a valid video file');
    }
  };

  const handleDrag = (e) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true);
    } else if (e.type === 'dragleave') {
      setDragActive(false);
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleFileChange(e.dataTransfer.files[0]);
    }
  };

  const handleSubmit = async () => {
    if (!file) {
      setError('Please select a video file first');
      return;
    }

    setIsUploading(true);
    setError(null);

    const formData = new FormData();
    formData.append('file', file);

    try {
      // Upload video and get analysis
      const response = await fetch(`${API_BASE_URL}/upload`, {
        method: 'POST',
        body: formData,
      });

      if (!response.ok) {
        throw new Error('Upload failed');
      }

      const uploadResult = await response.json();
      
      // Get analysis results
      const analysisResponse = await fetch(`${API_BASE_URL}/result/${uploadResult.session_id}`);
      
      if (!analysisResponse.ok) {
        throw new Error('Analysis retrieval failed');
      }

      const result = await analysisResponse.json();
      setAnalysisResult(result);
      
    } catch (err) {
      setError('Failed to analyze video. Please try again.');
      console.error('Error:', err);
    } finally {
      setIsUploading(false);
    }
  };

  const formatImprovement = (metric, value) => {
    switch (metric) {
      case 'words_per_minute':
        if (value < 120) return 'Increase speaking pace (aim for 120-160 WPM)';
        if (value > 160) return 'Slow down your speech for better clarity';
        return null;
      case 'filler_word_rate':
        if (value > 3) return 'Reduce filler words like "uh", "um", "like"';
        return null;
      case 'long_pause_count':
        if (value > 2) return 'Minimize long pauses during responses';
        return null;
      case 'eye_contact_score':
        if (value < 70) return 'Maintain more consistent eye contact';
        return null;
      default:
        return null;
    }
  };

  const getImprovements = () => {
    if (!analysisResult) return [];
    
    const improvements = [];
    
    const wpmImprovement = formatImprovement('words_per_minute', analysisResult.words_per_minute);
    if (wpmImprovement) improvements.push(wpmImprovement);
    
    const fillerImprovement = formatImprovement('filler_word_rate', analysisResult.filler_word_rate);
    if (fillerImprovement) improvements.push(fillerImprovement);
    
    const pauseImprovement = formatImprovement('long_pause_count', analysisResult.long_pause_count);
    if (pauseImprovement) improvements.push(pauseImprovement);
    
    const eyeContactImprovement = formatImprovement('eye_contact_score', analysisResult.eye_contact_score);
    if (eyeContactImprovement) improvements.push(eyeContactImprovement);
    
    return improvements;
  };

  return (
    <div className="container">
      <div className="header">
        <h1>AI Interview Readiness Analyzer</h1>
        <p>Analyze your interview performance with AI-powered insights</p>
      </div>

      {!analysisResult && (
        <div className="upload-section">
          <div 
            className={`upload-area ${dragActive ? 'dragover' : ''}`}
            onDragEnter={handleDrag}
            onDragLeave={handleDrag}
            onDragOver={handleDrag}
            onDrop={handleDrop}
            onClick={() => fileInputRef.current?.click()}
          >
            <div className="upload-icon">🎥</div>
            <div className="upload-text">
              {file ? file.name : 'Drop your interview video here'}
            </div>
            <div className="upload-hint">
              {file ? 'Click to change file' : 'or click to browse'}
            </div>
            <input
              ref={fileInputRef}
              type="file"
              className="file-input"
              accept="video/*"
              onChange={(e) => handleFileChange(e.target.files[0])}
            />
          </div>
          
          <button 
            className="btn"
            onClick={handleSubmit}
            disabled={!file || isUploading}
          >
            {isUploading ? 'Analyzing...' : 'Analyze Interview'}
          </button>

          {error && <div className="error">{error}</div>}
        </div>
      )}

      {isUploading && (
        <div className="loading">
          <div className="spinner"></div>
          <div className="loading-text">Analyzing your interview performance...</div>
        </div>
      )}

      {analysisResult && (
        <div className="results">
          <h2 className="section-title">Analysis Results</h2>
          
          <div className="score-container">
            <div className="confidence-score">
              <span className="score-text">{Math.round(analysisResult.overall_confidence)}</span>
            </div>
          </div>
          
          <div className="metrics-grid">
            <div className="metric-card">
              <div className="metric-value">{analysisResult.words_per_minute}</div>
              <div className="metric-label">Words per minute</div>
            </div>
            
            <div className="metric-card">
              <div className="metric-value">{analysisResult.filler_word_rate}%</div>
              <div className="metric-label">Filler words</div>
            </div>
            
            <div className="metric-card">
              <div className="metric-value">{analysisResult.long_pause_count}</div>
              <div className="metric-label">Long pauses</div>
            </div>
            
            <div className="metric-card">
              <div className="metric-value">{Math.round(analysisResult.eye_contact_score)}%</div>
              <div className="metric-label">Eye contact</div>
            </div>
          </div>

          {getImprovements().length > 0 && (
            <div className="improvements">
              <h3>Areas for Improvement:</h3>
              {getImprovements().map((improvement, index) => (
                <div key={index} className="improvement-item">
                  {improvement}
                </div>
              ))}
            </div>
          )}

          <div style={{ textAlign: 'center', marginTop: '30px' }}>
            <button 
              className="btn"
              onClick={() => {
                setAnalysisResult(null);
                setFile(null);
                if (fileInputRef.current) fileInputRef.current.value = '';
              }}
            >
              Analyze Another Video
            </button>
          </div>
        </div>
      )}
    </div>
  );
}

export default App;
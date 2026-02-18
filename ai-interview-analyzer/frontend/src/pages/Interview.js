import React, { useState, useRef, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import axios from 'axios';

const Interview = ({ currentSession }) => {
  const [recording, setRecording] = useState(false);
  const [mediaRecorder, setMediaRecorder] = useState(null);
  const [recordedBlob, setRecordedBlob] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [uploaded, setUploaded] = useState(false);
  const [analyzing, setAnalyzing] = useState(false);
  const videoRef = useRef(null);
  const recordedVideoRef = useRef(null);
  const navigate = useNavigate();

  useEffect(() => {
    if (!currentSession) {
      navigate('/');
    } else {
      startCamera();
    }
  }, [currentSession, navigate]);

  const startCamera = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ 
        video: true, 
        audio: true 
      });
      
      if (videoRef.current) {
        videoRef.current.srcObject = stream;
      }
    } catch (error) {
      console.error('Error accessing camera:', error);
      alert('Could not access camera. Please check permissions.');
    }
  };

  const startRecording = async () => {
    try {
      const stream = videoRef.current.srcObject;
      const recorder = new MediaRecorder(stream);
      const chunks = [];

      recorder.ondataavailable = (e) => chunks.push(e.data);
      recorder.onstop = () => {
        const blob = new Blob(chunks, { type: 'video/webm' });
        setRecordedBlob(blob);
        
        if (recordedVideoRef.current) {
          recordedVideoRef.current.src = URL.createObjectURL(blob);
        }
      };

      recorder.start();
      setMediaRecorder(recorder);
      setRecording(true);
    } catch (error) {
      console.error('Error starting recording:', error);
    }
  };

  const stopRecording = () => {
    if (mediaRecorder && recording) {
      mediaRecorder.stop();
      setRecording(false);
      
      // Stop all tracks
      const stream = videoRef.current.srcObject;
      stream.getTracks().forEach(track => track.stop());
    }
  };

  const uploadVideo = async () => {
    if (!recordedBlob || !currentSession) return;

    setUploading(true);
    
    try {
      const formData = new FormData();
      formData.append('file', recordedBlob, 'interview.webm');

      const response = await axios.post(
        `http://localhost:8000/api/v1/interview/${currentSession.id}/upload`,
        formData,
        {
          headers: {
            'Content-Type': 'multipart/form-data',
          },
        }
      );

      setUploaded(true);
      return response.data.file_path;
    } catch (error) {
      console.error('Error uploading video:', error);
      alert('Failed to upload video');
    } finally {
      setUploading(false);
    }
  };

  const analyzeInterview = async () => {
    if (!currentSession || !uploaded) return;

    setAnalyzing(true);
    
    try {
      await axios.post(`http://localhost:8000/api/v1/analysis/${currentSession.id}/process`);
      navigate(`/results/${currentSession.id}`);
    } catch (error) {
      console.error('Error analyzing interview:', error);
      alert('Failed to analyze interview');
    } finally {
      setAnalyzing(false);
    }
  };

  if (!currentSession) {
    return <div className="text-center py-12">Loading...</div>;
  }

  return (
    <div className="max-w-4xl mx-auto py-8 px-4">
      <div className="bg-white shadow rounded-lg p-6">
        <h2 className="text-2xl font-bold text-gray-900 mb-6">
          Interview Session: {currentSession.candidate_name}
        </h2>
        
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          {/* Recording Section */}
          <div>
            <h3 className="text-lg font-medium text-gray-900 mb-4">Recording</h3>
            
            {!recording && !recordedBlob && (
              <div className="text-center">
                <video
                  ref={videoRef}
                  autoPlay
                  muted
                  className="w-full h-64 bg-gray-200 rounded-lg mb-4"
                />
                <button
                  onClick={startRecording}
                  className="px-6 py-3 bg-red-600 text-white rounded-lg hover:bg-red-700 focus:outline-none focus:ring-2 focus:ring-red-500 focus:ring-offset-2"
                >
                  Start Recording
                </button>
              </div>
            )}

            {recording && (
              <div className="text-center">
                <div className="relative">
                  <video
                    ref={videoRef}
                    autoPlay
                    muted
                    className="w-full h-64 bg-gray-200 rounded-lg"
                  />
                  <div className="absolute top-2 right-2 flex items-center">
                    <div className="w-3 h-3 bg-red-500 rounded-full animate-pulse mr-2"></div>
                    <span className="text-red-600 font-medium">Recording...</span>
                  </div>
                </div>
                <button
                  onClick={stopRecording}
                  className="mt-4 px-6 py-3 bg-gray-600 text-white rounded-lg hover:bg-gray-700 focus:outline-none focus:ring-2 focus:ring-gray-500 focus:ring-offset-2"
                >
                  Stop Recording
                </button>
              </div>
            )}

            {recordedBlob && !uploaded && (
              <div className="text-center">
                <video
                  ref={recordedVideoRef}
                  controls
                  className="w-full h-64 bg-gray-200 rounded-lg mb-4"
                />
                <div className="space-y-3">
                  <button
                    onClick={uploadVideo}
                    disabled={uploading}
                    className="w-full px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 disabled:opacity-50"
                  >
                    {uploading ? 'Uploading...' : 'Upload Video'}
                  </button>
                  <button
                    onClick={startCamera}
                    className="w-full px-6 py-3 bg-gray-200 text-gray-800 rounded-lg hover:bg-gray-300 focus:outline-none focus:ring-2 focus:ring-gray-500 focus:ring-offset-2"
                  >
                    Re-record
                  </button>
                </div>
              </div>
            )}
          </div>

          {/* Instructions and Actions */}
          <div>
            <h3 className="text-lg font-medium text-gray-900 mb-4">Instructions</h3>
            <div className="bg-gray-50 rounded-lg p-4 mb-6">
              <ul className="space-y-2 text-gray-700">
                <li className="flex items-start">
                  <span className="text-blue-500 mr-2">•</span>
                  <span>Position yourself so your face is clearly visible</span>
                </li>
                <li className="flex items-start">
                  <span className="text-blue-500 mr-2">•</span>
                  <span>Look directly into the camera for best eye contact analysis</span>
                </li>
                <li className="flex items-start">
                  <span className="text-blue-500 mr-2">•</span>
                  <span>Answer common interview questions naturally</span>
                </li>
                <li className="flex items-start">
                  <span className="text-blue-500 mr-2">•</span>
                  <span>Recording length: 2-5 minutes recommended</span>
                </li>
              </ul>
            </div>

            {uploaded && (
              <div>
                <div className="bg-green-50 border border-green-200 rounded-lg p-4 mb-6">
                  <div className="flex">
                    <div className="flex-shrink-0">
                      <svg className="h-5 w-5 text-green-400" fill="currentColor" viewBox="0 0 20 20">
                        <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clipRule="evenodd" />
                      </svg>
                    </div>
                    <div className="ml-3">
                      <p className="text-sm text-green-700">
                        Video uploaded successfully!
                      </p>
                    </div>
                  </div>
                </div>
                
                <button
                  onClick={analyzeInterview}
                  disabled={analyzing}
                  className="w-full px-6 py-3 bg-green-600 text-white rounded-lg hover:bg-green-700 focus:outline-none focus:ring-2 focus:ring-green-500 focus:ring-offset-2 disabled:opacity-50"
                >
                  {analyzing ? 'Analyzing...' : 'Analyze Interview'}
                </button>
              </div>
            )}

            {!recordedBlob && (
              <div className="bg-blue-50 rounded-lg p-4">
                <h4 className="text-sm font-medium text-blue-800 mb-2">Recording Tips:</h4>
                <ul className="text-sm text-blue-700 list-disc list-inside space-y-1">
                  <li>Speak clearly at a moderate pace</li>
                  <li>Minimize filler words ("uh", "um", "like")</li>
                  <li>Maintain good posture</li>
                  <li>Keep hands visible and relaxed</li>
                </ul>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default Interview;